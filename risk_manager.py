class RiskManager:
    def __init__(self, risk_per_trade=0.01, tp_ratio=0.02, sl_ratio=0.01):
        self.risk_per_trade = risk_per_trade
        self.tp_ratio = tp_ratio
        self.sl_ratio = sl_ratio

    def calculate_position_size(self, balance, current_price, leverage):
        risk_amount = balance * self.risk_per_trade
        position_value = (risk_amount / self.sl_ratio) * leverage
        quantity = position_value / current_price
        return round(quantity, 3)

    def get_tp_sl_prices(self, entry_price, position_side):
        if position_side == "LONG":
            tp = entry_price * (1 + self.tp_ratio)
            sl = entry_price * (1 - self.sl_ratio)
        else:
            tp = entry_price * (1 - self.tp_ratio)
            sl = entry_price * (1 + self.sl_ratio)
        return round(tp, 2), round(sl, 2)