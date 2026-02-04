# AI Quant Alert System - PoC

A minimal, high-performance quantitative alert system designed to monitor cryptocurrency market anomalies in real-time.

## 🎯 Project Goal
To provide a functional end-to-end pipeline: **Data Fetching -> Quantitative Analysis -> Alert Triggering -> Visual Dashboard.**

## 🛠 Technology Stack
- **Backend:** Python 3.9+, FastAPI (Web Framework), Pandas (Data Analysis), Requests (API Client).
- **Frontend:** Vanilla JS, CSS3 (Glassmorphism), [Lightweight Charts v5](https://tradingview.github.io/lightweight-charts/) (High-performance visualization).
- **Data Source:** Binance Public REST API.

## 📂 Project Structure
```text
.
├── main.py              # Backend logic: FastAPI app, data processing, alert engine
├── requirements.txt     # Python dependencies
├── static/
│   ├── index.html       # Dashboard UI structure
│   ├── style.css        # Premium dark theme styling
│   └── script.js        # Frontend logic: Chart rendering and polling
└── README.md            # You are here
```

## 🧠 Quant Logic (Core Engine)

### 1. Data Processing
- **Interval:** 1 Hour (`1h`).
- **Lookback:** 24 periods for moving averages.
- **Metrics Calculated:**
  - `price_change`: `(Close - Open) / Open`
  - `avg_volume_24h`: Rolling mean of the last 24 volume records.

### 2. Alert Generation (Thresholds)
The system triggers an alert when **both** conditions are met:
- **Volume Spike:** Current Volume > `1.2x` 24h Average Volume.
- **Price Volatility:** |Price Change| > `1%`.

> [!NOTE]
> These thresholds are currently tuned for **Demo purposes**. Original high-conviction thresholds (2x volume, 3% price) can be restored in `main.py`.

## 🚀 Getting Started

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Run the System
```bash
python main.py
```

### 3. Access Dashboard
Open your browser to: `http://localhost:8000`

## 📡 API Endpoints
- `GET /`: Serves the dashboard.
- `GET /data`: Returns refined market data and alerts.
  - `klines`: OHLCV data formatted for charts.
  - `alerts`: List of historical alert events found in the current buffer.
  - `latest_alert`: The most recent alert object for HUD display.

## 🤖 Handover Instructions for AIs
- **Logic modification:** To change indicators, look at `process_data()` in `main.py`.
- **UI modification:** The chart consumes the `klines` array and overlays markers using `LightweightCharts.createSeriesMarkers`.
- **Deployment:** The system is container-ready and stateless (data is fetched on-demand).
