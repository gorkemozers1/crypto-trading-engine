import os
import pandas as pd

LOG_FILE = "trades_log.csv"

def analyze():
    if not os.path.exists(LOG_FILE):
        print(f"❌ '{LOG_FILE}' henüz oluşturulmamış. Lütfen botun en az bir işlem kapatmasını bekleyin.")
        return

    # CSV dosyasını oku
    df = pd.read_csv(LOG_FILE)

    # Sadece kapanmış pozisyonları filtrele
    closed_trades = df[df["Durum"].isin(["KAR (TP HIT)", "ZARAR (SL HIT)"])].copy()

    if closed_trades.empty:
        print(f"ℹ️ '{LOG_FILE}' dosyasında henüz kapanmış bir işlem bulunmuyor.")
        active_count = len(df[df["Durum"] == "AÇIK POZİSYON"])
        if active_count > 0:
            print(f"⏳ Şu an aktif olarak takip edilen {active_count} adet açık simülasyon pozisyonu var.")
        return

    # Sayısal sütunları float tipine çevir
    closed_trades["PnL (USDT)"] = pd.to_numeric(closed_trades["PnL (USDT)"], errors="coerce")
    closed_trades["PnL (%)"] = pd.to_numeric(closed_trades["PnL (%)"], errors="coerce")

    total_trades = len(closed_trades)
    winning_trades = len(closed_trades[closed_trades["PnL (USDT)"] > 0])
    losing_trades = len(closed_trades[closed_trades["PnL (USDT)"] <= 0])

    win_rate = (winning_trades / total_trades) * 100 if total_trades > 0 else 0.0
    total_pnl = closed_trades["PnL (USDT)"].sum()
    avg_pnl = closed_trades["PnL (USDT)"].mean()
    best_trade = closed_trades["PnL (USDT)"].max()
    worst_trade = closed_trades["PnL (USDT)"].min()

    active_trades_count = len(df[df["Durum"] == "AÇIK POZİSYON"])

    print("\n=======================================================")
    print("         📊 BOTSİNAL - PERFORMANS & PERFORMANS ANALİZİ   ")
    print("=======================================================")
    print(f" 📂 Toplam Kayıtlı İşlem  : {len(df)}")
    print(f" ⏳ Aktif Açık Pozisyonlar : {active_trades_count}")
    print(f" 🏁 Kapanan İşlem Sayısı  : {total_trades}")
    print("-------------------------------------------------------")
    print(f" ✅ Kazançlı İşlemler (TP) : {winning_trades}")
    print(f" ❌ Zararla Kapananlar(SL): {losing_trades}")
    print(f" 🎯 Kazanma Oranı (WinRate): %{win_rate:.2f}")
    print("-------------------------------------------------------")
    pnl_symbol = "+" if total_pnl > 0 else ""
    print(f" 💵 Toplam Net PnL (USDT) : {pnl_symbol}${total_pnl:.2f}")
    print(f" 📈 Ortalama İşlem PnL     : ${avg_pnl:.2f}")
    print(f" 🚀 En İyi İşlem           : ${best_trade:.2f}")
    print(f" 🔻 En Kötü İşlem          : ${worst_trade:.2f}")
    print("=======================================================\n")

    # Son 5 Kapanan İşlemi Göster
    print("📋 SON KAPAPAN 5 İŞLEM DETAYI:")
    print(closed_trades[["Tarih", "Sembol", "Yön", "Durum", "PnL (USDT)", "PnL (%)"]].tail(5).to_string(index=False))
    print("\n")

if __name__ == "__main__":
    analyze()