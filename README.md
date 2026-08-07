# 🚀 Algorithmic Trading & Risk Management Engine

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite)
![Binance](https://img.shields.io/badge/Binance-Futures_API-F3BA2F?style=for-the-badge&logo=binance)
![Architecture](https://img.shields.io/badge/Architecture-Defensive_Programming-green?style=for-the-badge)

Çoklu finansal kripto varlıklarda canlı piyasa verilerini analiz eden, trend filtreleri ve teknik indikatörler ile işlem kararları alan; **sistem sağlığı, bakiye koruması ve veri kalıcılığı (State Recovery)** odaklı geliştirilmiş modüler algoritmik ticaret motoru.

---

## 👨‍💻 Geliştirici & Tasarım Felsefesi

Bu proje, sadece çalışan bir ticaret algoritması değil; **"Savunmacı Programlama" (Defensive Programming)** prensiplerini merkeze alan bir mühendislik yaklaşımıyla inşa edilmiştir.

Finansal piyasalardaki öngörülemeyen dalgalanmalara karşı sistem mimarisi tasarlanırken 3 temel ilke gözetilmiştir:
1. **Sermaye Koruma:** Kar etmekten daha öncelikli olan, mevcut kasayı korumaktır. (Devre Kesiciler ve Otomatik Risk-Free Seviyeleri).
2. **Kalıcı Durum Yönetimi (State Persistence):** Donanım veya ağ kesintilerinde veri kaybı yaşamamak ve kaldığı yerden sorunsuz devam edebilmek.
3. **Multi-Timeframe Onay Mimarisi:** Düşük zaman dilimlerindeki gürültüleri (fakeout) engellemek adına üst zaman dilimleriyle trend doğrulaması yapmak.

---

## 🛠️ Öne Çıkan Teknik Özellikler

### 🛡️ Gelişmiş Risk & Kasa Yönetimi
* **Maksimum Açık Pozisyon Sınırı (Correlation Protection):** Piyasada anlık sert düşüş/yükselişlerde kasanın aynı anda tüm paritelerde terste kalmasını önlemek için aktif pozisyon sayısı dinamik olarak sınırlandırılır.
* **Günlük Devre Kesici (Circuit Breaker):** Belirlenen günlük maksimum kayıp eşiğine (%5) ulaşıldığında sistem otomatik olarak yeni işlem almayı durdurur ve kendini korumaya alır.
* **Break-Even (Risk-Free Trade):** Pozisyon belirli bir kar oranına ulaştığında Stop-Loss seviyesini otomatik olarak **Giriş Fiyatına (Entry)** çeker. İşlem terse dönse dahi zarar ihtimali sıfırlanır.

### 📊 Strateji & Trend Filtreleme Mimarisi
* **Çoklu Zaman Dilimi (MTF) Onayı:** 15 dakikalık grafikte oluşan alım-satım sinyalleri, 1 saatlik ana trendin (EMA200) yönüyle çelişiyorsa işlem otomatik olarak iptal edilir.
* **İndikatör Entegrasyonu:** Trend yönü tespiti için `EMA (Exponential Moving Average)`, momentum doğrulaması için `RSI (Relative Strength Index)` algoritmaları kullanılır.

### 🗄️ Veri Kalıcılığı & Simülasyon (Paper Trading)
* **SQLite Veritabanı Entegrasyonu:** Tüm işlemler, açılış/kapanış fiyatları ve PnL bilgileri SQLite veritabanında saklanır. Bot kapansa dahi açık pozisyonlar veritabanından okunarak takibe devam edilir.
* **Dual-Mode Çalışma:** Hem sıfır riskli geriye dönük/canlı simülasyon (Paper Trading) hem de Binance Futures API ile gerçek zamanlı borsa işlemleri gerçekleştirebilir.

---

## 🏗️ Sistem Mimarisi ve Akış

[ Piyasa Verisi (OHLCV) ]
│
▼
[ İndikatör Hesaplama (EMA, RSI) ]
│
▼
[ Sinyal Analizi (15m) ] ──(Sinyal Var mı?)──► [ HAYIR ] ──► Bekle
│ Evet
▼
[ MTF Trend Filtresi (1h) ] ──(Trendle Çelişiyor mu?)──► [ EVET ] ──► İptal Et
│ Hayır (Onaylandı)
▼
[ Risk & Bakiye Kontrolü (Max Position / Circuit Breaker) ]
│
▼
[ Emir Verme & SQLite DB Kaydı ]
│
▼
[ Canlı Pozisyon Takibi & Break-Even Güncellemesi ]

---

## 💻 Kullanılan Teknolojiler

* **Dil:** Python 3.10+
* **Borsa Entegrasyonu:** CCXT (CryptoCurrency eXchange Trading Library)
* **Veri Analizi:** Pandas, NumPy
* **Veritabanı:** SQLite3
* **Ortam Yönetimi:** `python-dotenv`

---

⚠️ Yasal Uyarı / Disclaimer
Bu yazılım yalnızca eğitim, araştırma ve kişisel portföy sergileme amacıyla geliştirilmiştir. Finansal tavsiye içermez. Kripto varlık işlemleri yüksek risk içerir ve sermaye kaybına yol açabilir.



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
This software is developed strictly for educational, research, and portfolio demonstration purposes. It does not constitute financial advice. Cryptocurrency trading involves substantial financial risk and can lead to capital loss.#   c r y p t o - t r a d i n g - e n g i n e  
 