import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BINANCE_API_KEY")
SECRET_KEY = os.getenv("BINANCE_SECRET_KEY")

# Mod Ayarı
TESTNET = True  # True: Simülasyon (Paper Trading) | False: Canlı Borsa

# Coin ve Kaldıraç Listesi
SYMBOLS = [
    'BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'XRP/USDT', 'AVAX/USDT',
    'LINK/USDT', 'DOGE/USDT', 'SUI/USDT', 'NEAR/USDT', 'ADA/USDT'
]
TIMEFRAME = '15m'
LEVERAGE = 10

# ==================== [YENİ EKLENEN FİLTRELER] ====================
# 1. Risk & Kasa Yönetimi
MAX_ACTIVE_TRADES = 3          # Aynı anda maksimum 3 açık pozisyona izin ver
DAILY_LOSS_LIMIT_PCT = 5.0     # Günlük %5 kasa kaybında bot o gün yeni işlem açmaz (Devre Kesici)

# 2. Strateji Filtreleri
USE_MTF_FILTER = True          # Çoklu Zaman Dilimi (MTF) Trend Filtresi Aktif
MTF_TIMEFRAME = '1h'           # 1 Saatlik ana trende bak
ENABLE_BREAK_EVEN = True       # Kar %1.0'e ulaşınca Stop-Loss seviyesini Giriş Fiyatına çek (Risk-Free)
BREAK_EVEN_TRIGGER = 1.0       # Risk-Free için gereken kar yüzdesi (%)