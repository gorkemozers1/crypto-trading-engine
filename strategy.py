import pandas as pd

class Strategy:
    def calculate_indicators(self, df):
        df["ema200"] = df["close"].ewm(span=200, adjust=False).mean()
        df["ema9"] = df["close"].ewm(span=9, adjust=False).mean()
        df["ema21"] = df["close"].ewm(span=21, adjust=False).mean()

        df["vol_sma"] = df["volume"].rolling(window=20).mean()

        delta = df["close"].diff()
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        avg_gain = gain.ewm(alpha=1/14, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/14, adjust=False).mean()

        rs = avg_gain / avg_loss
        df["rsi"] = 100 - (100 / (1 + rs))
        return df

    def analyze(self, df):
        if len(df) < 200:
            return None

        df = self.calculate_indicators(df)

        curr = df.iloc[-1]
        prev = df.iloc[-2]

        is_uptrend = curr["close"] > curr["ema200"]
        is_downtrend = curr["close"] < curr["ema200"]
        
        # Hacim Şartı: Ortalama hacmin %80'ine ulaşması yeterli
        volume_ok = curr["volume"] > (curr["vol_sma"] * 0.8)

        # LONG Sinyali (Esnetilmiş RSI: 40 - 70)
        if is_uptrend and prev["ema9"] <= prev["ema21"] and curr["ema9"] > curr["ema21"]:
            if 40 <= curr["rsi"] <= 70 and volume_ok:
                return "LONG"

        # SHORT Sinyali (Esnetilmiş RSI: 30 - 60)
        if is_downtrend and prev["ema9"] >= prev["ema21"] and curr["ema9"] < curr["ema21"]:
            if 30 <= curr["rsi"] <= 60 and volume_ok:
                return "SHORT"

        return None