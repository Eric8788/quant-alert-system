// === AI Quant Alert - Frontend Script (V2 Upgrade) ===
// Compatible with Lightweight Charts v5.x

let chart = null;
let candlestickSeries = null;
let volumeSeries = null;
let alertsData = [];
let currentMarkersPrimitive = null;

// ============== STATE ==============

let activeSymbol = 'BTC-USD';
let activeStrategy = 'vol_price';
let isViewingHistorical = false;
let lastFetchedData = null; // Cache for instant "Back to Current"
let rulesConfig = {}; // Store all strategy rules

// ============== INITIALIZATION ==============

function initChart() {
    const container = document.getElementById('chart-container');

    chart = LightweightCharts.createChart(container, {
        layout: {
            background: { type: 'solid', color: 'transparent' },
            textColor: '#9ca3af',
        },
        grid: {
            vertLines: { color: 'rgba(59, 130, 246, 0.1)' },
            horzLines: { color: 'rgba(59, 130, 246, 0.1)' },
        },
        crosshair: {
            mode: LightweightCharts.CrosshairMode.Normal,
        },
        rightPriceScale: {
            borderColor: 'rgba(59, 130, 246, 0.3)',
        },
        timeScale: {
            borderColor: 'rgba(59, 130, 246, 0.3)',
            timeVisible: true,
            secondsVisible: false,
        },
    });

    candlestickSeries = chart.addSeries(LightweightCharts.CandlestickSeries, {
        upColor: '#10b981',
        downColor: '#ef4444',
        borderUpColor: '#10b981',
        borderDownColor: '#ef4444',
        wickUpColor: '#10b981',
        wickDownColor: '#ef4444',
    });

    volumeSeries = chart.addSeries(LightweightCharts.HistogramSeries, {
        color: '#3b82f6',
        priceFormat: { type: 'volume' },
        priceScaleId: 'volume',
    });

    volumeSeries.priceScale().applyOptions({
        scaleMargins: { top: 0.85, bottom: 0 },
    });

    new ResizeObserver(entries => {
        if (entries.length === 0 || entries[0].target !== container) return;
        const { width, height } = entries[0].contentRect;
        chart.applyOptions({ width, height });
    }).observe(container);

    chart.subscribeCrosshairMove(handleCrosshairMove);
}

async function initConfig() {
    try {
        const response = await fetch('/config');
        const config = await response.json();

        // Populate Asset Selector
        const assetSelector = document.getElementById('asset-selector');
        assetSelector.innerHTML = Object.entries(config.assets).map(([id, name]) =>
            `<option value="${id}">${name}</option>`
        ).join('');

        // Populate Strategy Selector
        const strategySelector = document.getElementById('strategy-selector');
        strategySelector.innerHTML = Object.entries(config.strategies).map(([id, name]) =>
            `<option value="${id}">${name}</option>`
        ).join('');

        // Store Rules Map
        rulesConfig = config.active_rules;

        // Event Listeners
        assetSelector.addEventListener('change', (e) => {
            activeSymbol = e.target.value;
            isViewingHistorical = false;
            document.getElementById('back-to-current').classList.add('hidden');
            update();
        });

        strategySelector.addEventListener('change', (e) => {
            activeStrategy = e.target.value;
            isViewingHistorical = false;
            document.getElementById('back-to-current').classList.add('hidden');

            // Update Active Rules Panel Dynamically
            if (rulesConfig[activeStrategy]) {
                updateRulesPanel(rulesConfig[activeStrategy]);
            }

            update();
        });

        // Initial Rules Render
        if (rulesConfig[activeStrategy]) {
            updateRulesPanel(rulesConfig[activeStrategy]);
        }

    } catch (error) {
        console.error('Error fetching config:', error);
    }
}

// ============== DATA FETCHING ==============

async function fetchData() {
    try {
        const response = await fetch(`/data?symbol=${activeSymbol}&strategy=${activeStrategy}`);
        const data = await response.json();
        lastFetchedData = data; // Cache the data
        return data;
    } catch (error) {
        console.error('Error fetching data:', error);
        return null;
    }
}

async function fetchStatus() {
    try {
        const response = await fetch('/status');
        return await response.json();
    } catch (error) {
        console.error('Error fetching status:', error);
        return null;
    }
}

// ============== CHART UPDATE ==============

// Reusable series options
const candlestickOptions = {
    upColor: '#10b981',
    downColor: '#ef4444',
    borderUpColor: '#10b981',
    borderDownColor: '#ef4444',
    wickUpColor: '#10b981',
    wickDownColor: '#ef4444',
};

const volumeOptions = {
    color: '#3b82f6',
    priceFormat: { type: 'volume' },
    priceScaleId: 'volume',
};

function updateChart(klines, alerts) {
    if (!klines || klines.length === 0) return;

    alertsData = alerts || [];

    // 1. Preserve current zoom/scroll position
    const visibleRange = chart.timeScale().getVisibleLogicalRange();

    // 2. Remove old series to wipe all markers/data clean
    if (candlestickSeries) chart.removeSeries(candlestickSeries);
    if (volumeSeries) chart.removeSeries(volumeSeries);

    // 3. Re-create series
    candlestickSeries = chart.addSeries(LightweightCharts.CandlestickSeries, candlestickOptions);
    volumeSeries = chart.addSeries(LightweightCharts.HistogramSeries, volumeOptions);

    volumeSeries.priceScale().applyOptions({
        scaleMargins: { top: 0.85, bottom: 0 },
    });

    // 4. Prepare and Set Data
    const candleData = klines.map(k => ({
        time: k.time,
        open: k.open,
        high: k.high,
        low: k.low,
        close: k.close,
    }));

    const volumeData = klines.map(k => ({
        time: k.time,
        value: k.volume,
        color: k.close >= k.open ? 'rgba(16, 185, 129, 0.5)' : 'rgba(239, 68, 68, 0.5)',
    }));

    candlestickSeries.setData(candleData);
    volumeSeries.setData(volumeData);

    // 5. Add Markers (Freshly created series = No duplicates)
    if (alerts && alerts.length > 0) {
        const markers = alerts.map(alert => {
            const isBullish = alert.signal_type === 'Bullish';
            return {
                time: Math.floor(new Date(alert.time).getTime() / 1000),
                position: 'aboveBar',
                color: isBullish ? '#10b981' : '#ef4444',
                shape: 'circle',
                text: isBullish ? '📈' : '📉',
            };
        });
        LightweightCharts.createSeriesMarkers(candlestickSeries, markers);
    }

    // 6. Restore Viewport
    if (visibleRange) {
        chart.timeScale().setVisibleLogicalRange(visibleRange);
    } else {
        chart.timeScale().fitContent();
    }
}

// ============== MARKET MONITOR UPDATES ==============

function updateMarketPanel(data) {
    if (!data) return;

    const { current_state, latest_alert } = data;

    if (!isViewingHistorical && current_state) {
        renderMarketState(current_state);
    }

    if (!isViewingHistorical) {
        if (latest_alert) {
            renderAlertDetail(latest_alert);
        } else {
            renderNoAlert();
        }
    }
}

function renderMarketState(state) {
    const display = document.getElementById('current-market-display');
    const statusClass = state.status;
    const statusText = statusClass.toUpperCase();

    const simBadge = state.is_simulated ?
        `<div style="background: rgba(245, 158, 11, 0.2); color: #f59e0b; border: 1px solid #f59e0b; padding: 2px 8px; border-radius: 4px; font-size: 0.7rem; font-weight: 600; margin-bottom: 0.75rem; display: inline-block;">⚠️ SIMULATED DATA</div>` : '';

    display.innerHTML = `
        ${simBadge}
        <div class="alert-time" style="margin-bottom: 0.75rem;">🕒 ${state.time_display}</div>
        <div class="stat-row">
            <span>Price Change</span>
            <span class="value ${state.price_change_pct >= 0 ? 'positive' : 'negative'}">${state.price_change_pct >= 0 ? '+' : ''}${state.price_change_pct}%</span>
        </div>
        <div class="stat-row">
            <span>Volume Ratio</span>
            <span class="value">${state.volume_ratio}×</span>
        </div>
        <div class="stat-row">
            <span>Close Price</span>
            <span class="value">$${state.close.toLocaleString()}</span>
        </div>
        <div style="margin-top: 1rem;">
            <span class="status-label-badge ${statusClass}">${statusText}</span>
            <span style="font-size: 0.7rem; color: var(--text-secondary); margin-left: 0.5rem;">
                Threshold Readiness: ${state.readiness}%
            </span>
        </div>
    `;
}

function renderAlertDetail(alert) {
    const display = document.getElementById('alert-detail-display');

    const isBullish = alert.signal_type === 'Bullish';
    const signalClass = isBullish ? 'bullish' : 'bearish';
    const signalText = alert.signal_type_cn || (isBullish ? '看涨信号 📈' : '看跌信号 📉');
    const signalEmoji = alert.signal_emoji || (isBullish ? '🟢' : '🔴');

    display.innerHTML = `
        <div class="signal-badge ${signalClass}" style="margin-top: 0.5rem;">
            <span class="emoji">${signalEmoji}</span>
            <span>${signalText}</span>
        </div>
        <div class="alert-time">⏰ ${alert.time_display}</div>
        <div class="alert-explanation">
            <div class="explanation-label">💡 Analysis (${alert.strategy_name})</div>
            <div class="explanation-text">${alert.explanation}</div>
        </div>
    `;
}

function renderNoAlert() {
    const display = document.getElementById('alert-detail-display');
    display.innerHTML = '<p class="no-alert-text">No active alert triggered in current period.</p>';
}

// ============== RULES & STATUS PANELS ==============

function updateRulesPanel(rulesData) {
    const rulesDisplay = document.getElementById('rules-display');
    if (!rulesData) return;

    let rulesHtml = rulesData.rules.map(rule => `
        <div class="rule-item">
            <div class="rule-name">Rule ${rule.id}: ${rule.name}</div>
            <div class="rule-description">${rule.description}</div>
        </div>
    `).join('');

    rulesHtml += `<div class="rule-logic">⚡ ${rulesData.logic}</div>`;
    rulesDisplay.innerHTML = rulesHtml;

    const lookbackEl = document.getElementById('lookback-value');
    if (lookbackEl) lookbackEl.textContent = rulesData.lookback_window;
}

function updateStatusPanel(statusData) {
    const statusDisplay = document.getElementById('status-display');
    if (!statusData) return;

    statusDisplay.innerHTML = `
        <div class="status-item"><span class="status-label">Data Source</span><span class="status-value">${statusData.data_source}</span></div>
        <div class="status-item"><span class="status-label">Update Frequency</span><span class="status-value">${statusData.update_frequency}</span></div>
        <div class="status-item"><span class="status-label">Alert Logic</span><span class="status-value">${statusData.alert_logic}</span></div>
        <div class="status-item"><span class="status-label">Trading Execution</span><span class="status-value safe">${statusData.trading_execution}</span></div>
        <div class="status-item"><span class="status-label">Mode</span><span class="status-value">${statusData.mode}</span></div>
    `;
}

// ============== INTERACTION ==============

function handleCrosshairMove(param) {
    const tooltip = document.getElementById('marker-tooltip');
    if (!tooltip) return;

    if (!param.time || alertsData.length === 0) {
        tooltip.classList.add('hidden');
        return;
    }

    const alertAtTime = alertsData.find(alert => {
        const alertTime = Math.floor(new Date(alert.time).getTime() / 1000);
        return alertTime === param.time;
    });

    if (!alertAtTime) {
        tooltip.classList.add('hidden');
        return;
    }

    tooltip.classList.remove('hidden');
    const isBullish = alertAtTime.signal_type === 'Bullish';
    const signalClass = isBullish ? 'bullish' : 'bearish';
    const signalText = alertAtTime.signal_type_cn || (isBullish ? '看涨信号' : '看跌信号');

    tooltip.className = `marker-tooltip ${signalClass}`;
    tooltip.innerHTML = `
        <div class="tooltip-title ${signalClass}">${isBullish ? '📈' : '📉'} ${signalText}</div>
        <div class="tooltip-row"><span>Time</span><span class="tooltip-value">${alertAtTime.time_display}</span></div>
        <div class="tooltip-row"><span>Vol Ratio</span><span class="tooltip-value">${alertAtTime.volume_ratio}×</span></div>
        <div class="tooltip-row"><span>Price Chg</span><span class="tooltip-value">${alertAtTime.price_change_pct >= 0 ? '+' : ''}${alertAtTime.price_change_pct}%</span></div>
        <div class="tooltip-rules">
            <div class="tooltip-rules-title">Rules Satisfied:</div>
            ${(alertAtTime.rules_triggered || []).map(rule => `<div class="tooltip-rule-item">${rule}</div>`).join('')}
        </div>
    `;

    if (param.point) {
        tooltip.style.left = `${param.point.x + 15}px`;
        tooltip.style.top = `${param.point.y + 15}px`;
    }
}

function setupChartInteraction() {
    chart.subscribeClick(param => {
        if (!param.time || alertsData.length === 0) return;

        const clickedAlert = alertsData.find(alert => {
            const alertTime = Math.floor(new Date(alert.time).getTime() / 1000);
            return alertTime === param.time;
        });

        if (clickedAlert) {
            isViewingHistorical = true;
            document.getElementById('back-to-current').classList.remove('hidden');
            renderAlertDetail(clickedAlert);
        }
    });

    document.getElementById('back-to-current').addEventListener('click', () => {
        isViewingHistorical = false;
        document.getElementById('back-to-current').classList.add('hidden');
        // Use cached data for instant response
        if (lastFetchedData) {
            updateMarketPanel(lastFetchedData);
        }
        update(); // Still trigger background fetch to stay fresh
    });
}

// ============== INFO PANELS SYNC ==============

function updateObservedPanel(symbol, strategyName) {
    const symbolEl = document.querySelector('.stats-box .stat-row:nth-child(2) .value');
    if (symbolEl) symbolEl.textContent = symbol;

    // We can also update the strategy display if we had a slot for it
}

// ============== MAIN LOOP ==============

async function update() {
    const data = await fetchData();
    if (data) {
        updateChart(data.klines, data.alerts);
        updateMarketPanel(data);

        // Update observed panel with current symbol
        const assetSelector = document.getElementById('asset-selector');
        const selectedAssetName = assetSelector.options[assetSelector.selectedIndex]?.text || activeSymbol;
        updateObservedPanel(selectedAssetName);
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    initChart();
    setupChartInteraction();
    await initConfig();
    updateStatusPanel(await fetchStatus());
    update();
    setInterval(update, 60000);
});
