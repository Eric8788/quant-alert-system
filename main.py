import requests
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta, timezone
import yfinance as yf
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

app = FastAPI()

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# ============== QUANT RULES CONFIGURATION ==============
# These are the active rules used by the alert engine.
# Defined here for transparency and easy reference.

VOLUME_THRESHOLD = 1.2  # Current volume must exceed this multiple of 24h average
PRICE_CHANGE_THRESHOLD = 0.01  # Absolute price change must exceed 1%
LOOKBACK_PERIODS = 24  # Number of 1-hour periods for average calculation

QUANT_RULES = {
    "vol_price": {
        "asset": "Asset",
        "timeframe": "1 Hour",
        "lookback_window": f"{LOOKBACK_PERIODS} hours",
        "rules": [
            {
                "id": 1,
                "name": "Volume Spike",
                "description": f"Current 1-hour volume > {VOLUME_THRESHOLD}× average volume of the past {LOOKBACK_PERIODS} hours",
                "threshold": f"{VOLUME_THRESHOLD}×"
            },
            {
                "id": 2,
                "name": "Price Volatility",
                "description": f"Absolute 1-hour price change > {int(PRICE_CHANGE_THRESHOLD * 100)}%",
                "threshold": f"{int(PRICE_CHANGE_THRESHOLD * 100)}%"
            }
        ],
        "logic": "Both rules must be satisfied (AND condition)"
    },
    "rsi_reversal": {
        "asset": "Asset",
        "timeframe": "1 Hour",
        "lookback_window": "14 periods",
        "rules": [
            {
                "id": 1,
                "name": "RSI Oversold",
                "description": "Relative Strength Index (14) < 25",
                "threshold": "< 25"
            },
            {
                "id": 2,
                "name": "RSI Overbought",
                "description": "Relative Strength Index (14) > 75",
                "threshold": "> 75"
            }
        ],
        "logic": "Matches either condition (OR)"
    }
}

SYSTEM_STATUS = {
    "data_source": "Yahoo Finance API",
    "update_frequency": "Every 1 hour (auto-refresh every 60s)",
    "alert_logic": "Rule-based (deterministic, no prediction)",
    "trading_execution": "Disabled (observation only)",
    "mode": "Educational Demo"
}

# ============== ASSET & STRATEGY CONFIG ==============

SUPPORTED_ASSETS = {
    "BTC-USD": "BTC (Bitcoin)",
    "TSLA": "Tesla Inc.",
    "AAPL": "Apple Inc.",
    "NVDA": "NVIDIA Corp."
}

STRATEGIES = {
    "vol_price": "Volume Spike + Price Change",
    "rsi_reversal": "RSI Reversal (Oversold/Overbought)"
}

# ============== ROUTES ==============

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

@app.get("/config")
async def get_config():
    """Returns available assets and strategies."""
    return {
        "assets": SUPPORTED_ASSETS,
        "strategies": STRATEGIES,
        "active_rules": QUANT_RULES
    }

@app.get("/status")
async def get_status():
    """Returns system status for transparency."""
    return SYSTEM_STATUS

@app.get("/data")
async def get_data(symbol: str = "BTC-USD", strategy: str = "vol_price"):
    """Fetch market data and run alerts."""
    df = fetch_market_data(symbol, interval="1h", limit=500)
    
    if df.empty:
        # Fallback to mock data if fetch fails
        df = generate_mock_data(symbol)
        
    df = process_data(df)
    alerts = check_alerts(df, strategy)
    
    # Convert to format lightweight-charts needs
    klines = df.to_dict(orient="records")
    
    # Format open_time for JSON serialization and sanitize values
    for k in klines:
        k["time"] = int(k["open_time"].timestamp())
        # Clean up numpy types and handle NaNs
        for key, value in k.items():
            if key == "open_time":
                continue
            
            # Convert numpy floats to native python floats
            if isinstance(value, (np.float32, np.float64)):
                value = float(value)
            
            # Replace NaN/Inf with None (null in JSON)
            if isinstance(value, float) and (np.isnan(value) or np.isinf(value)):
                k[key] = None
            else:
                k[key] = value
            
    # Latest market state for the panel
    latest = df.iloc[-1]
    
    avg_vol = latest.get("avg_volume_24h", 0)
    if pd.isna(avg_vol) or avg_vol == 0:
         volume_ratio = 0
    else:
         volume_ratio = latest["volume"] / avg_vol

    # Sanitize latest state values
    price_change = latest.get("price_change", 0)
    if pd.isna(price_change): price_change = 0
    
    close_price = latest.get("close", 0)
    if pd.isna(close_price): close_price = 0
    
    current_state = {
        "time_display": latest["open_time"].strftime("%Y-%m-%d %H:%M"),
        "price_change_pct": round(price_change * 100, 2),
        "volume_ratio": round(volume_ratio, 2),
        "close": round(close_price, 3),
        "readiness": min(round((volume_ratio / VOLUME_THRESHOLD) * 100, 1), 100), # Simplified usage
        "status": "normal",
        "is_simulated": False
    }
    
    # Check if latest candle triggered an alert
    latest_alert = None
    if alerts:
        last_alert = alerts[-1]
        # If alert time matches last candle time
        if last_alert["time"] == latest["open_time"].isoformat():
            latest_alert = last_alert
            current_state["status"] = "alert"
            
    return {
        "klines": klines,
        "alerts": alerts,
        "current_state": current_state,
        "latest_alert": latest_alert
    }

# ============== NETWORK CONFIG ==============
# If you are in a region where Yahoo Finance is blocked, set your proxy here.
# Example: "http://127.0.0.1:7890"
PROXY_URL = None 

# ============== DATA FUNCTIONS ==============

def generate_mock_data(symbol="BTC-USD", limit=500):
    """Generate realistic fake data for demo purposes when offline."""
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(hours=limit)
    
    dates = pd.date_range(start=start_time, end=end_time, freq="1h", tz=timezone.utc)
    
    # Base price and volatility
    base_price = 50000 if "BTC" in symbol else 150
    volatility = 0.02
    
    # Generate random walk prices
    prices = [base_price]
    for _ in range(len(dates) - 1):
        change = random.normalvariate(0, base_price * volatility / 10)
        prices.append(prices[-1] + change)
        
    df = pd.DataFrame({
        "open_time": dates,
        "close": prices
    })
    
    # Generate OHL and Volume derived from close
    df["open"] = df["close"].shift(1).fillna(base_price)
    df["high"] = df[["open", "close"]].max(axis=1) * (1 + abs(np.random.normal(0, 0.005, size=len(df))))
    df["low"] = df[["open", "close"]].min(axis=1) * (1 - abs(np.random.normal(0, 0.005, size=len(df))))
    df["volume"] = np.random.randint(1000, 10000, size=len(df)).astype(float)
    
    # Add multiple spikes for alerts (both volume AND price change)
    # This ensures alerts are generated in demo mode
    num_spikes = random.randint(3, 8)
    spike_indices = random.sample(range(max(30, len(df) - 100), len(df) - 1), min(num_spikes, len(df) - 30))
    
    for spike_idx in spike_indices:
        # Volume spike (3x to 6x)
        df.loc[spike_idx, "volume"] *= random.uniform(3, 6)
        
        # Price spike (> 1% change)
        direction = random.choice([1, -1])
        price_change = random.uniform(0.015, 0.04)  # 1.5% to 4% change
        original_open = df.loc[spike_idx, "open"]
        df.loc[spike_idx, "close"] = original_open * (1 + direction * price_change)
        
        # Adjust high/low for consistency
        if direction > 0:
            df.loc[spike_idx, "high"] = df.loc[spike_idx, "close"] * 1.005
            df.loc[spike_idx, "low"] = df.loc[spike_idx, "open"] * 0.995
        else:
            df.loc[spike_idx, "high"] = df.loc[spike_idx, "open"] * 1.005
            df.loc[spike_idx, "low"] = df.loc[spike_idx, "close"] * 0.995
    
    return df

def fetch_market_data(symbol="BTC-USD", interval="1h", limit=500):
    """Fetch data from Yahoo Finance."""
    try:
        # Configure proxy if set
        if PROXY_URL:
            # yfinance uses requests internally, but global proxy setting is safer
            # or pass session. We'll try setting env vars locally or using yf params if available
            # Recent yfinance versions respect standard proxy env vars
            import os
            os.environ["HTTP_PROXY"] = PROXY_URL
            os.environ["HTTPS_PROXY"] = PROXY_URL

        # yfinance period mapping
        # 1h interval usually requires max 730 days, using 1mo is safe for recent data
        df = yf.download(symbol, interval=interval, period="6mo", progress=False)
        
        if df.empty:
            return pd.DataFrame()

        # Reset index to get 'Date' or 'Datetime' as a column
        df = df.reset_index()
        
        # Handle MultiIndex columns (yfinance > 0.2.x)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        
        # Standardize columns to lowercase
        df.columns = [c.lower() for c in df.columns]
        
        # Rename 'datetime' or 'date' to 'open_time' for compatibility
        if 'datetime' in df.columns:
            df = df.rename(columns={'datetime': 'open_time'})
        elif 'date' in df.columns:
            df = df.rename(columns={'date': 'open_time'})
            
        # Ensure 'open_time' is datetime
        df['open_time'] = pd.to_datetime(df['open_time'], utc=True)
        
        # Round to minute to remove microsecond discrepancies
        df['open_time'] = df['open_time'].dt.floor('min')
        
        # Remove duplicates based on open_time
        df = df.drop_duplicates(subset=['open_time'], keep='last')
        
        # Keep only necessary columns and limit rows
        required_cols = ["open_time", "open", "high", "low", "close", "volume"]
        # yfinance can return MultiIndex columns if multiple tickers, but we request one.
        # Just in case, we flatten or select simple names is handled by yf usually for single ticker.
        
        # Check if columns exist (yfinance might return 'adj close')
        available_cols = [c for c in required_cols if c in df.columns]
        df = df[available_cols].tail(limit)
        
        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()

def process_data(df):
    if df.empty:
        return df
    df["price_change"] = (df["close"] - df["open"]) / df["open"]
    df["avg_volume_24h"] = df["volume"].rolling(window=LOOKBACK_PERIODS).mean()
    return df


def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def check_alerts(df, strategy="vol_price"):
    alerts = []
    
    if df.empty:
        return alerts

    # Pre-calculate indicators
    if strategy == "rsi_reversal":
        df['rsi'] = calculate_rsi(df['close'])

    seen_timestamps = set()
    for index, row in df.iterrows():
        if pd.isna(row["avg_volume_24h"]) or row["avg_volume_24h"] == 0:
            continue
        
        volume_ratio = row["volume"] / row["avg_volume_24h"]
        price_change_pct = row["price_change"] * 100
        
        triggered = False
        rules_triggered = []
        signal_type = "Neutral"
        explanation = ""
        
        # Strategy 1: Volume Spike + Price Change
        if strategy == "vol_price":
            rule1_met = volume_ratio >= VOLUME_THRESHOLD
            rule2_met = abs(row["price_change"]) >= PRICE_CHANGE_THRESHOLD
            
            if rule1_met and rule2_met:
                triggered = True
                rules_triggered = ["Volume Spike", "Price Volatility"]
                signal_type = "Bullish" if row["price_change"] > 0 else "Bearish"
                explanation = (f"Volume was {volume_ratio:.2f}x (> {VOLUME_THRESHOLD}x) AND price "
                               f"moved by {price_change_pct:.2f}% (> {int(PRICE_CHANGE_THRESHOLD*100)}%). "
                               "Both rules satisfied.")

        # Strategy 2: RSI Reversal
        elif strategy == "rsi_reversal":
            rsi_val = row.get('rsi', 50) # Default to 50 if NaN
            if pd.isna(rsi_val): continue

            if rsi_val <= 25:
                triggered = True
                rules_triggered = ["RSI Oversold (< 25)"]
                signal_type = "Bullish"
                explanation = f"RSI is {rsi_val:.1f}, indicating Oversold conditions. Potential reversal up."
            elif rsi_val >= 75:
                triggered = True
                rules_triggered = ["RSI Overbought (> 75)"]
                signal_type = "Bearish"
                explanation = f"RSI is {rsi_val:.1f}, indicating Overbought conditions. Potential pullback."

        if triggered:
            timestamp_iso = row["open_time"].isoformat()
            if timestamp_iso in seen_timestamps:
                continue
            seen_timestamps.add(timestamp_iso)
            
            alerts.append({
                "time": timestamp_iso,
                "strategy_name": STRATEGIES.get(strategy, strategy),
                "volume_ratio": round(volume_ratio, 2),
                "price_change_pct": round(price_change_pct, 2),
                "rules_triggered": rules_triggered,
                "signal_type": signal_type,
                "explanation": explanation
            })
            
    return alerts

SYSTEM_STATUS = {
    "data_source": "Yahoo Finance API",
    "update_frequency": "Every 1 hour (auto-refresh every 60s)",
    "alert_logic": "Rule-based (deterministic, no prediction)",
    "trading_execution": "Disabled (observation only)",
    "mode": "Educational Demo"
}

# ============== ASSET & STRATEGY CONFIG ==============

SUPPORTED_ASSETS = {
    "BTC-USD": "BTC (Bitcoin)",
    "TSLA": "Tesla Inc.",
    "AAPL": "Apple Inc.",
    "NVDA": "NVIDIA Corp."
}

STRATEGIES = {
    "vol_price": "Volume Spike + Price Change",
    "rsi_reversal": "RSI Reversal (Oversold/Overbought)"
}

# ============== ROUTES ==============

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')

@app.get("/config")
async def get_config():
    """Returns available assets and strategies."""
    return {
        "assets": SUPPORTED_ASSETS,
        "strategies": STRATEGIES,
        "active_rules": QUANT_RULES
    }

@app.get("/status")
async def get_status():
    """Returns system status for transparency."""
    return SYSTEM_STATUS

# ============== NETWORK CONFIG ==============
# If you are in a region where Yahoo Finance is blocked, set your proxy here.
# Example: "http://127.0.0.1:7890"
PROXY_URL = None 

# ============== DATA FUNCTIONS ==============

def generate_mock_data(symbol="BTC-USD", limit=500):
    """Generate realistic fake data for demo purposes when offline."""
    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(hours=limit)
    
    dates = pd.date_range(start=start_time, end=end_time, freq="1h", tz=timezone.utc)
    
    # Base price and volatility
    base_price = 50000 if "BTC" in symbol else 150
    volatility = 0.02
    
    # Generate random walk prices
    prices = [base_price]
    for _ in range(len(dates) - 1):
        change = random.normalvariate(0, base_price * volatility / 10)
        prices.append(prices[-1] + change)
        
    df = pd.DataFrame({
        "open_time": dates,
        "close": prices
    })
    
    # Generate OHL and Volume derived from close
    df["open"] = df["close"].shift(1).fillna(base_price)
    df["high"] = df[["open", "close"]].max(axis=1) * (1 + abs(np.random.normal(0, 0.005, size=len(df))))
    df["low"] = df[["open", "close"]].min(axis=1) * (1 - abs(np.random.normal(0, 0.005, size=len(df))))
    df["volume"] = np.random.randint(1000, 10000, size=len(df)).astype(float)
    
    # Add multiple spikes for alerts (both volume AND price change)
    # This ensures alerts are generated in demo mode
    num_spikes = random.randint(3, 8)
    spike_indices = random.sample(range(max(30, len(df) - 100), len(df) - 1), min(num_spikes, len(df) - 30))
    
    for spike_idx in spike_indices:
        # Volume spike (3x to 6x)
        df.loc[spike_idx, "volume"] *= random.uniform(3, 6)
        
        # Price spike (> 1% change)
        direction = random.choice([1, -1])
        price_change = random.uniform(0.015, 0.04)  # 1.5% to 4% change
        original_open = df.loc[spike_idx, "open"]
        df.loc[spike_idx, "close"] = original_open * (1 + direction * price_change)
        
        # Adjust high/low for consistency
        if direction > 0:
            df.loc[spike_idx, "high"] = df.loc[spike_idx, "close"] * 1.005
            df.loc[spike_idx, "low"] = df.loc[spike_idx, "open"] * 0.995
        else:
            df.loc[spike_idx, "high"] = df.loc[spike_idx, "open"] * 1.005
            df.loc[spike_idx, "low"] = df.loc[spike_idx, "close"] * 0.995
    
    return df

def fetch_market_data(symbol="BTC-USD", interval="1h", limit=500):
    """Fetch data from Yahoo Finance."""
    try:
        # Configure proxy if set
        if PROXY_URL:
            # yfinance uses requests internally, but global proxy setting is safer
            # or pass session. We'll try setting env vars locally or using yf params if available
            # Recent yfinance versions respect standard proxy env vars
            import os
            os.environ["HTTP_PROXY"] = PROXY_URL
            os.environ["HTTPS_PROXY"] = PROXY_URL

        # yfinance period mapping
        # 1h interval usually requires max 730 days, using 1mo is safe for recent data
        df = yf.download(symbol, interval=interval, period="6mo", progress=False)
        
        if df.empty:
            return pd.DataFrame()

        # Reset index to get 'Date' or 'Datetime' as a column
        df = df.reset_index()
        
        # Handle MultiIndex columns (yfinance > 0.2.x)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        
        # Standardize columns to lowercase
        df.columns = [c.lower() for c in df.columns]
        
        # Rename 'datetime' or 'date' to 'open_time' for compatibility
        if 'datetime' in df.columns:
            df = df.rename(columns={'datetime': 'open_time'})
        elif 'date' in df.columns:
            df = df.rename(columns={'date': 'open_time'})
            
        # Ensure 'open_time' is datetime
        df['open_time'] = pd.to_datetime(df['open_time'], utc=True)
        
        # Round to minute to remove microsecond discrepancies
        df['open_time'] = df['open_time'].dt.floor('min')
        
        # Remove duplicates based on open_time
        df = df.drop_duplicates(subset=['open_time'], keep='last')
        
        # Keep only necessary columns and limit rows
        required_cols = ["open_time", "open", "high", "low", "close", "volume"]
        # yfinance can return MultiIndex columns if multiple tickers, but we request one.
        # Just in case, we flatten or select simple names is handled by yf usually for single ticker.
        
        # Check if columns exist (yfinance might return 'adj close')
        available_cols = [c for c in required_cols if c in df.columns]
        df = df[available_cols].tail(limit)
        
        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()

def process_data(df):
    if df.empty:
        return df
    df["price_change"] = (df["close"] - df["open"]) / df["open"]
    df["avg_volume_24h"] = df["volume"].rolling(window=LOOKBACK_PERIODS).mean()
    return df


def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def check_alerts(df, strategy="vol_price"):
    alerts = []
    
    if df.empty:
        return alerts

    # Pre-calculate indicators
    if strategy == "rsi_reversal":
        df['rsi'] = calculate_rsi(df['close'])

    seen_timestamps = set()
    for index, row in df.iterrows():
        if pd.isna(row["avg_volume_24h"]) or row["avg_volume_24h"] == 0:
            continue
        
        volume_ratio = row["volume"] / row["avg_volume_24h"]
        price_change_pct = row["price_change"] * 100
        
        triggered = False
        rules_triggered = []
        signal_type = "Neutral"
        explanation = ""
        
        # Strategy 1: Volume Spike + Price Change
        if strategy == "vol_price":
            rule1_met = volume_ratio >= VOLUME_THRESHOLD
            rule2_met = abs(row["price_change"]) >= PRICE_CHANGE_THRESHOLD
            
            if rule1_met and rule2_met:
                triggered = True
                rules_triggered = ["Volume Spike", "Price Volatility"]
                signal_type = "Bullish" if row["price_change"] > 0 else "Bearish"
                explanation = (f"Volume was {volume_ratio:.2f}x (> {VOLUME_THRESHOLD}x) AND price "
                               f"moved by {price_change_pct:.2f}% (> {int(PRICE_CHANGE_THRESHOLD*100)}%). "
                               "Both rules satisfied.")

        # Strategy 2: RSI Reversal
        elif strategy == "rsi_reversal":
            rsi_val = row.get('rsi', 50) # Default to 50 if NaN
            if pd.isna(rsi_val): continue

            if rsi_val <= 30:
                triggered = True
                rules_triggered = ["RSI Oversold (< 30)"]
                signal_type = "Bullish"
                explanation = f"RSI is {rsi_val:.1f}, indicating Oversold conditions. Potential reversal up."
            elif rsi_val >= 70:
                triggered = True
                rules_triggered = ["RSI Overbought (> 70)"]
                signal_type = "Bearish"
                explanation = f"RSI is {rsi_val:.1f}, indicating Overbought conditions. Potential pullback."

        if triggered:
            timestamp_iso = row["open_time"].isoformat()
            if timestamp_iso in seen_timestamps:
                continue
            seen_timestamps.add(timestamp_iso)
            
            alerts.append({
                "time": timestamp_iso,
                "strategy_name": STRATEGIES.get(strategy, strategy),
                "volume_ratio": round(volume_ratio, 2),
                "price_change_pct": round(price_change_pct, 2),
                "rules_triggered": rules_triggered,
                "signal_type": signal_type,
                "explanation": explanation
            })
            
    return alerts

@app.get("/data")
async def get_data(symbol: str = "BTC-USD", strategy: str = "vol_price"):
    df = fetch_market_data(symbol)
    
    is_mock = False
    if df.empty:
        print("Fetching failed, generating mock data...")
        df = generate_mock_data(symbol)
        is_mock = True
        
    df = process_data(df)
    alerts = check_alerts(df, strategy)
    
    klines = []
    for index, row in df.iterrows():
        klines.append({
            "time": int(row["open_time"].timestamp()), 
            "open": row["open"],
            "high": row["high"],
            "low": row["low"],
            "close": row["close"],
            "volume": row["volume"]
        })
        
    if df.empty:
        # Return empty state if data fetch failed AND mock gen failed (unlikely)
        return {
            "klines": [],
            "alerts": [],
            "latest_alert": None,
            "current_state": None
        }

    latest_row = df.iloc[-1]
    v_ratio = latest_row["volume"] / latest_row["avg_volume_24h"]
    p_change_abs = abs(latest_row["price_change"])
    
    # Status calculation relative to relevant thresholds
    # We use a combined "readiness" score for monitoring
    v_score = v_ratio / VOLUME_THRESHOLD
    p_score = p_change_abs / PRICE_CHANGE_THRESHOLD
    
    if strategy == "vol_price":
        score = min(v_score, p_score)
    elif strategy == "price_only":
        score = p_score
    else: # vol_only
        score = v_score
        
    status = "normal"
    if score >= 1.0:
        status = "alert"
    elif score >= 0.7:
        status = "monitoring"
    
    current_state = {
        "timestamp": latest_row["open_time"].isoformat(),
        "time_display": latest_row["open_time"].strftime("%Y-%m-%d %H:%M"),
        "price_change_pct": round(latest_row["price_change"] * 100, 2),
        "volume_ratio": round(v_ratio, 2),
        "close": latest_row["close"],
        "status": status,
        "readiness": round(score * 100, 1),
        "is_simulated": is_mock  # Flag for frontend to show
    }
    
    latest_alert = alerts[-1] if alerts else None
    
    return {
        "klines": klines,
        "alerts": alerts,
        "latest_alert": latest_alert,
        "current_state": current_state
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
