# 🚀 Algorithmic Trading & Risk Management Engine

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite)
![Binance](https://img.shields.io/badge/Binance-Futures_API-F3BA2F?style=for-the-badge&logo=binance)
![Architecture](https://img.shields.io/badge/Architecture-Defensive_Programming-green?style=for-the-badge)

A modular algorithmic trading engine engineered for multi-asset cryptocurrency trading. It analyzes real-time market data and makes execution decisions using trend filters and technical indicators, with a core design focus on **system stability, capital preservation, and state recovery**.

---

## 👨‍💻 Developer & Design Philosophy

This project goes beyond a standard trading script—it is built with an engineering mindset centered around **Defensive Programming** principles.

When designing the system architecture to withstand unpredictable market volatility, three core principles guided the implementation:
1. **Capital Preservation:** Protecting existing equity takes strict priority over chasing profits (via Circuit Breakers and automated Risk-Free levels).
2. **State Persistence:** Preventing state loss during hardware or network failures and seamlessly resuming execution from the exact last state.
3. **Multi-Timeframe Confirmation Architecture:** Validating signals against higher timeframes to filter out low-timeframe market noise and fakeouts.

---

## 🛠️ Key Technical Features

### 🛡️ Advanced Risk & Capital Management
* **Max Open Position Limit (Correlation Protection):** Dynamically caps active trades to prevent over-exposure across correlated pairs during sharp market moves.
* **Daily Circuit Breaker:** Automatically halts new trade executions for 24 hours if the daily maximum drawdown threshold (e.g., 5%) is hit.
* **Break-Even (Risk-Free Trade):** Automatically adjusts the Stop-Loss to the **Entry Price** once a position reaches a defined profit target, eliminating downside risk.

### 📊 Strategy & Trend Filtering Architecture
* **Multi-Timeframe (MTF) Confirmation:** Evaluates 15-minute execution signals against the 1-hour primary trend (EMA200), discarding signals that conflict with higher-timeframe direction.
* **Indicator Integration:** Uses `EMA (Exponential Moving Average)` for trend direction and `RSI (Relative Strength Index)` for momentum validation.

### 🗄️ Data Persistence & Simulation (Paper Trading)
* **SQLite Database Integration:** Persists active trades, execution prices, and PnL metrics in an SQLite database. The engine reconstructs active state from the database upon restarting.
* **Dual-Mode Operation:** Supports zero-risk live paper trading/simulation as well as live order placement via Binance Futures API.

---

## 🏗️ System Architecture & Execution Flow

[ Real-Time Market Data (OHLCV) ]
│
▼
[ Technical Indicators (EMA, RSI) ]
│
▼
[ Signal Analysis (15m) ] ──(Signal Detected?)──► [ NO ] ──► Standby / Wait
│ Yes
▼
[ MTF Trend Filter (1h) ] ──(Trend Conflict?)───► [ YES ] ──► Cancel Signal
│ No (Confirmed)
▼
[ Risk & Capital Checks (Max Positions / Circuit Breaker) ]
│
▼
[ Order Execution & SQLite DB Persistence ]
│
▼
[ Active Position Management & Break-Even Tracking ]

---

## 💻 Tech Stack

* **Language:** Python 3.10+
* **Exchange Integration:** CCXT (CryptoCurrency eXchange Trading Library)
* **Data Processing:** Pandas, NumPy
* **Database:** SQLite3
* **Environment Management:** `python-dotenv`

⚠️ Disclaimer
This software is developed strictly for educational, research, and portfolio demonstration purposes. It does not constitute financial advice. Cryptocurrency trading involves substantial financial risk and can lead to capital loss.
