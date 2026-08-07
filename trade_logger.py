import sqlite3
import csv
import os
from datetime import datetime

class TradeLogger:
    def __init__(self, db_filename="bot_database.db", csv_filename="trades_log.csv"):
        self.db_filename = db_filename
        self.csv_filename = csv_filename
        self.active_trades = []
        self._init_db()
        self._init_csv()
        self._load_active_trades_from_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_filename)

    def _init_db(self):
        """SQLite veritabanı tablosunu oluşturur (Yoksa)"""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                symbol TEXT,
                side TEXT,
                entry_price REAL,
                amount REAL,
                tp_price REAL,
                sl_price REAL,
                status TEXT,
                exit_price REAL,
                pnl_usdt REAL,
                pnl_pct REAL,
                is_break_even INTEGER DEFAULT 0
            )
        ''')
        conn.commit()
        conn.close()

    def _init_csv(self):
        """CSV yedek dosyasını oluşturur"""
        if not os.path.exists(self.csv_filename):
            with open(self.csv_filename, mode='w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "Tarih", "Sembol", "Yön", "Giriş Fiyatı", "Miktar", 
                    "TP Fiyatı", "SL Fiyatı", "Durum", "Çıkış Fiyatı", "PnL (USDT)", "PnL (%)"
                ])

    def _load_active_trades_from_db(self):
        """Bot kapandığında/yeniden başladığında açık pozisyonları veritabanından hafızaya yükler."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, timestamp, symbol, side, entry_price, amount, tp_price, sl_price, is_break_even 
            FROM trades 
            WHERE status = 'AÇIK POZİSYON'
        ''')
        rows = cursor.fetchall()
        conn.close()

        self.active_trades = []
        for row in rows:
            trade = {
                "db_id": row[0],
                "timestamp": row[1],
                "symbol": row[2],
                "side": row[3],
                "entry_price": row[4],
                "amount": row[5],
                "tp_price": row[6],
                "sl_price": row[7],
                "is_break_even": bool(row[8])
            }
            self.active_trades.append(trade)

        if self.active_trades:
            print(f" 🗄️ [SQLITE] Veritabanından {len(self.active_trades)} adet kapanmamış açık pozisyon başarıyla geri yüklendi!")

    def log_open_trade(self, symbol, side, entry_price, amount, tp_price, sl_price):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 1. SQLite Veritabanına Ekle
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO trades (timestamp, symbol, side, entry_price, amount, tp_price, sl_price, status, is_break_even)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'AÇIK POZİSYON', 0)
        ''', (timestamp, symbol, side.upper(), entry_price, amount, tp_price, sl_price))
        db_id = cursor.lastrowid
        conn.commit()
        conn.close()

        # 2. Hafızadaki aktif pozisyonlar listesine ekle
        trade = {
            "db_id": db_id,
            "timestamp": timestamp,
            "symbol": symbol,
            "side": side.upper(),
            "entry_price": entry_price,
            "amount": amount,
            "tp_price": tp_price,
            "sl_price": sl_price,
            "is_break_even": False
        }
        self.active_trades.append(trade)
        
        # 3. CSV Dosyasına da yedekle
        with open(self.csv_filename, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                timestamp, symbol, side.upper(), entry_price, amount, 
                tp_price, sl_price, "AÇIK POZİSYON", "-", "-", "-"
            ])
        print(f" 💾 [SQLITE & CSV] {symbol} işlemi veritabanına kaydedildi (ID: {db_id}).")

    def check_simulated_positions(self, symbol, current_high, current_low, current_close):
        import config
        remaining_trades = []

        for trade in self.active_trades:
            if trade["symbol"] != symbol:
                remaining_trades.append(trade)
                continue

            entry = trade["entry_price"]
            side = trade["side"]
            db_id = trade.get("db_id")

            # --- 1. BREAK-EVEN (Sıfır Risk) KONTROLÜ ---
            if config.ENABLE_BREAK_EVEN and not trade["is_break_even"]:
                if side in ["BUY", "LONG"]:
                    profit_pct = ((current_high - entry) / entry) * 100
                    if profit_pct >= config.BREAK_EVEN_TRIGGER:
                        trade["sl_price"] = entry  # Stop Loss'u giriş fiyatına çek
                        trade["is_break_even"] = True
                        
                        # SQLite Güncelle
                        conn = self._get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE trades SET sl_price = ?, is_break_even = 1 WHERE id = ?", (entry, db_id))
                        conn.commit()
                        conn.close()
                        
                        print(f" 🛡️ [{symbol}] Kar %{profit_pct:.2f} seviyesine ulaştı! Stop Loss Giriş Fiyatına ({entry}) Çekildi (Risk-Free Trade).")
                else:  # SHORT
                    profit_pct = ((entry - current_low) / entry) * 100
                    if profit_pct >= config.BREAK_EVEN_TRIGGER:
                        trade["sl_price"] = entry
                        trade["is_break_even"] = True
                        
                        # SQLite Güncelle
                        conn = self._get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE trades SET sl_price = ?, is_break_even = 1 WHERE id = ?", (entry, db_id))
                        conn.commit()
                        conn.close()
                        
                        print(f" 🛡️ [{symbol}] Kar %{profit_pct:.2f} seviyesine ulaştı! Stop Loss Giriş Fiyatına ({entry}) Çekildi (Risk-Free Trade).")

            # --- 2. TP / SL KAPANIS KONTROLÜ ---
            hit_tp, hit_sl = False, False
            exit_price = 0.0

            if side in ["BUY", "LONG"]:
                if current_high >= trade["tp_price"]:
                    hit_tp = True
                    exit_price = trade["tp_price"]
                elif current_low <= trade["sl_price"]:
                    hit_sl = True
                    exit_price = trade["sl_price"]
            else:  # SHORT
                if current_low <= trade["tp_price"]:
                    hit_tp = True
                    exit_price = trade["tp_price"]
                elif current_high >= trade["sl_price"]:
                    hit_sl = True
                    exit_price = trade["sl_price"]

            if hit_tp or hit_sl:
                if hit_tp:
                    status = "KAR (TP HIT)"
                elif hit_sl and trade["is_break_even"]:
                    status = "BAŞABAŞ (BREAK-EVEN)"
                else:
                    status = "ZARAR (SL HIT)"
                
                if side in ["BUY", "LONG"]:
                    pnl_pct = ((exit_price - entry) / entry) * 100
                    pnl_usdt = (exit_price - entry) * trade["amount"]
                else:
                    pnl_pct = ((entry - exit_price) / entry) * 100
                    pnl_usdt = (entry - exit_price) * trade["amount"]

                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # 1. SQLite DB Kapanış Güncelleme
                conn = self._get_connection()
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE trades 
                    SET status = ?, exit_price = ?, pnl_usdt = ?, pnl_pct = ?
                    WHERE id = ?
                ''', (status, exit_price, round(pnl_usdt, 2), round(pnl_pct, 2), db_id))
                conn.commit()
                conn.close()

                # 2. CSV Güncelleme / Ekleme
                with open(self.csv_filename, mode='a', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        timestamp, symbol, side, entry, trade["amount"],
                        trade["tp_price"], trade["sl_price"], status, exit_price, round(pnl_usdt, 2), round(pnl_pct, 2)
                    ])

                print(f"\n 🎯 [{symbol} KAPANDI] {status} | Çıkış: {exit_price} USDT | PnL: ${pnl_usdt:.2f} (%{pnl_pct:.2f})")
            else:
                remaining_trades.append(trade)

        self.active_trades = remaining_trades

    def get_today_loss_pct(self, initial_balance):
        """Bugünkü toplam zararı SQLite veritabanından hızlıca hesaplar (Devre kesici için)"""
        today_str = datetime.now().strftime("%Y-%m-%d") + "%"
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT SUM(pnl_usdt) 
            FROM trades 
            WHERE timestamp LIKE ? AND status != 'AÇIK POZİSYON'
        ''', (today_str,))
        result = cursor.fetchone()[0]
        conn.close()

        total_today_pnl = result if result is not None else 0.0

        if total_today_pnl < 0:
            loss_pct = (abs(total_today_pnl) / initial_balance) * 100
            return loss_pct
        return 0.0