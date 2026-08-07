import ccxt
import pandas as pd
import config
from trade_logger import TradeLogger

class ExchangeHandler:
    def __init__(self):
        self.is_testnet = config.TESTNET
        self.logger = TradeLogger()
        
        exchange_config = {
            'enableRateLimit': True,
            'timeout': 10000,
            'options': {'defaultType': 'future'}
        }
        
        # Gerçek hesapta API anahtarlarını kullan
        if not self.is_testnet:
            exchange_config['apiKey'] = config.API_KEY
            exchange_config['secret'] = config.SECRET_KEY

        self.exchange = ccxt.binanceusdm(exchange_config)

    def set_leverage(self, symbol, leverage):
        if self.is_testnet:
            return
        try:
            self.exchange.set_leverage(leverage, symbol)
        except Exception as e:
            print(f"[{symbol}] Kaldıraç ayarlanırken hata: {e}")

    def get_balance(self):
        if self.is_testnet:
            # Simülasyon başlangıç bakiyesi
            return 10000.0
        try:
            balance = self.exchange.fetch_balance()
            return float(balance['USDT']['free'])
        except Exception as e:
            print(f"Bakiye okuma hatası: {e}")
            return 0.0

    def fetch_ohlcv(self, symbol, timeframe, limit=250):
        candles = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        df = pd.DataFrame(candles, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        return df

    def get_open_positions(self, symbol):
        if self.is_testnet:
            # Simülasyonda aktif pozisyon var mı kontrol et
            for trade in self.logger.active_trades:
                if trade["symbol"] == symbol:
                    return trade
            return None
        try:
            positions = self.exchange.fetch_positions([symbol])
            for pos in positions:
                if float(pos['contracts']) > 0:
                    return pos
        except Exception as e:
            print(f"Pozisyon kontrol hatası: {e}")
        return None

    def create_order(self, symbol, side, amount, tp_price, sl_price, entry_price=0.0):
        if self.is_testnet:
            print("\n================ [SİMÜLASYON EMİR GİRİLDİ] ================")
            print(f" İşlem Yönü : {side.upper()}")
            print(f" Sembol     : {symbol}")
            print(f" Giriş Fiyatı: {entry_price} USDT")
            print(f" Miktar     : {amount}")
            print(f" Take Profit: {tp_price} USDT")
            print(f" Stop Loss  : {sl_price} USDT")
            print("===========================================================\n")
            
            # İşlemi hafızaya ve CSV günlüğüne kaydet
            self.logger.log_open_trade(symbol, side, entry_price, amount, tp_price, sl_price)
            return {"status": "simulated"}

        try:
            order = self.exchange.create_market_order(symbol, side, amount)
            opposite_side = "sell" if side == "buy" else "buy"
            
            # Gerçek Binance hesabında TP ve SL emirleri aç
            self.exchange.create_order(symbol, 'TAKE_PROFIT_MARKET', opposite_side, amount, None, {'stopPrice': tp_price})
            self.exchange.create_order(symbol, 'STOP_MARKET', opposite_side, amount, None, {'stopPrice': sl_price})
            
            print(f"\n 🔥 [CANLI BİNANCE EMRİ GİRİLDİ] {symbol} | Yön: {side.upper()} | Miktar: {amount}")
            return order
        except Exception as e:
            print(f"Binance canlı emir hatası: {e}")
            return None