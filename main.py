import time
import config
from exchange import ExchangeHandler
from strategy import Strategy
from risk_manager import RiskManager

def run_bot():
    print("--- Gelişmiş Risk & Filtre Destekli Algo-Trading Bot Başlatıldı ---")
    exchange = ExchangeHandler()
    strategy = Strategy()
    risk_mgr = RiskManager()

    for symbol in config.SYMBOLS:
        exchange.set_leverage(symbol, config.LEVERAGE)

    while True:
        try:
            # --- A. GÜNLÜK DEVRE KESİCİ KONTROLÜ ---
            balance = exchange.get_balance()
            today_loss_pct = exchange.logger.get_today_loss_pct(balance)

            if today_loss_pct >= config.DAILY_LOSS_LIMIT_PCT:
                print(f"\n 🚨 [DEVRE KESİCİ TETİKLENDİ] Bugünkü toplam zarar %{today_loss_pct:.2f} (Sınır: %{config.DAILY_LOSS_LIMIT_PCT}). Bot güvenlik için 1 saat dinlenmeye geçiyor...")
                time.sleep(3600)
                continue

            # --- B. MAKSİMUM AÇIK POZİSYON SINIRI KONTROLÜ ---
            active_trade_count = len(exchange.logger.active_trades) if config.TESTNET else 0
            
            print(f"\n======================= [YENİ TARAMA DÖNGÜSÜ] (Aktif Pozisyon: {active_trade_count}/{config.MAX_ACTIVE_TRADES}) =======================")

            for symbol in config.SYMBOLS:
                # 1. Ham veriyi çek ve İNDİKATÖRLERİ HESAPLA
                df = exchange.fetch_ohlcv(symbol, config.TIMEFRAME)
                df = strategy.calculate_indicators(df)
                curr = df.iloc[-1]
                
                # 2. Simülasyon açık pozisyon durumlarını kontrol et
                if config.TESTNET:
                    exchange.logger.check_simulated_positions(
                        symbol, curr['high'], curr['low'], curr['close']
                    )

                # 3. Zaten açık pozisyon var mı kontrol et
                open_pos = exchange.get_open_positions(symbol)
                if open_pos:
                    print(f" ⚠️ [{symbol:<9}] Aktif Pozisyon Var ({open_pos['side']}) -> Pas geçiliyor.")
                    continue

                # 4. Maksimum pozisyon sınırına ulaşıldıysa yeni analiz yapma
                if active_trade_count >= config.MAX_ACTIVE_TRADES:
                    print(f" ✋ Maksimum açık pozisyon sınırına ({config.MAX_ACTIVE_TRADES}) ulaşıldı. Yeni işlem aranmıyor.")
                    break

                # 5. Sinyal Analizi Yap
                signal = strategy.analyze(df)

                # --- C. ÇOKLU ZAMAN DİLİMİ (MTF - 1 SAATLİK) TREND FİLTRESİ ---
                if signal and config.USE_MTF_FILTER:
                    df_1h = exchange.fetch_ohlcv(symbol, config.MTF_TIMEFRAME)
                    df_1h = strategy.calculate_indicators(df_1h)
                    curr_1h = df_1h.iloc[-1]
                    
                    is_1h_uptrend = curr_1h["close"] > curr_1h["ema200"]

                    # Signal LONG ama 1 Saatlik Trend DÜŞEN ise İşlemi İptal Et
                    if signal == "LONG" and not is_1h_uptrend:
                        print(f" 🛑 [{symbol}] 15m LONG sinyali var FAKAT 1 Saatlik Trend DÜŞEN! Filtreye Takıldı (İptal).")
                        signal = None
                    # Signal SHORT ama 1 Saatlik Trend YÜKSELEN ise İşlemi İptal Et
                    elif signal == "SHORT" and is_1h_uptrend:
                        print(f" 🛑 [{symbol}] 15m SHORT sinyali var FAKAT 1 Saatlik Trend YÜKSELEN! Filtreye Takıldı (İptal).")
                        signal = None

                if signal:
                    curr_price = curr['close']
                    quantity = risk_mgr.calculate_position_size(balance, curr_price, config.LEVERAGE)
                    tp_price, sl_price = risk_mgr.get_tp_sl_prices(curr_price, signal)
                    side = "buy" if signal == "LONG" else "sell"

                    print(f"\n 🔥 [{symbol} - MTF ONAYLI SİNYAL!] Yön: {signal} | Fiyat: {curr_price} USDT")
                    exchange.create_order(symbol, side, quantity, tp_price, sl_price, entry_price=curr_price)
                    active_trade_count += 1
                else:
                    is_uptrend = curr["close"] > curr["ema200"]
                    trend_str = "YÜKSELEN" if is_uptrend else "DÜŞEN"
                    print(f" 🔍 [{symbol:<9}] {curr['close']:<9.2f} USDT | Trend: {trend_str:<8} | RSI: {curr['rsi']:<4.1f}")

                time.sleep(1)

        except Exception as e:
            print(f"Döngü hatası: {e}")

        print("---------------------------------------------------------------------")
        print("Tarama tamamlandı. 15 saniye sonra tekrar kontrol edilecek...")
        time.sleep(15)

if __name__ == "__main__":
    run_bot()