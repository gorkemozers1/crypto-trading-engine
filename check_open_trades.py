import config
from exchange import ExchangeHandler

def check_open():
    exchange = ExchangeHandler()
    if not exchange.logger.active_trades:
        print("ℹ️ Şu an aktif takip edilen simülasyon pozisyonu bulunmuyor.")
        return

    print("\n==========================================================================================")
    print("                           ⌛ AKTİF AÇIK POZİSYONLAR CANLI DURUM                          ")
    print("==========================================================================================")
    print(f"{'Sembol':<10} | {'Yön':<5} | {'Giriş Fiyatı':<12} | {'Anlık Fiyat':<12} | {'TP Fiyatı':<12} | {'Anlık PnL (USDT)':<18} | {'PnL (%)':<8}")
    print("-" * 90)

    total_unrealized_pnl = 0.0

    for trade in exchange.logger.active_trades:
        symbol = trade["symbol"]
        side = trade["side"]
        entry = trade["entry_price"]
        amount = trade["amount"]
        tp = trade["tp_price"]

        df = exchange.fetch_ohlcv(symbol, config.TIMEFRAME, limit=1)
        curr_price = df.iloc[-1]['close']

        if side in ["BUY", "LONG"]:
            pnl_pct = ((curr_price - entry) / entry) * 100
            pnl_usdt = (curr_price - entry) * amount
        else:
            pnl_pct = ((entry - curr_price) / entry) * 100
            pnl_usdt = (entry - curr_price) * amount

        total_unrealized_pnl += pnl_usdt
        sign = "+" if pnl_usdt > 0 else ""

        print(f"{symbol:<10} | {side:<5} | {entry:<12.2f} | {curr_price:<12.2f} | {tp:<12.2f} | {sign}${pnl_usdt:<17.2f} | %{pnl_pct:<.2f}")

    print("==========================================================================================")
    sign_tot = "+" if total_unrealized_pnl > 0 else ""
    print(f" 💵 Toplam Anlık Henüz Realize Olmamış Kar/Zarar: {sign_tot}${total_unrealized_pnl:.2f}")
    print("==========================================================================================\n")

if __name__ == "__main__":
    check_open()