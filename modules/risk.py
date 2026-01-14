class RiskManager:
    def __init__(self, daily_loss_limit=0.02, max_drawdown_amount=1000):
        self.daily_loss_limit = daily_loss_limit
        self.max_drawdown_amount = max_drawdown_amount

    def calculate_lot_size(self, equity, risk_percent, sl_pips, pip_value=10.0):
        """
        Calculates position size based on risk percentage.
        Formula: (Equity * RiskPercent) / (SL_Pips * PipValue)
        """
        if sl_pips == 0:
            return 0.01
        
        risk_amount = equity * (risk_percent / 100.0)
        # Prevent division by zero if pip_value is weird
        if pip_value <= 0: 
            pip_value = 10.0
            
        lot_size = risk_amount / (sl_pips * pip_value)
        
        # Round to nearest 0.01 (standard lot step)
        return max(round(lot_size, 2), 0.01)

    def check_safeguards(self, account_info, symbol_tick):
        """
        Checks global risk rules.
        :return: True if safe to trade, False otherwise.
        """
        if account_info is None:
            return False

        # Simple equity protector
        # If equity drops below a certain hard number (e.g. 50% of deposit)
        if account_info.equity < self.max_drawdown_amount:
            print(f"Risk Alert: Equity ({account_info.equity}) below danger level ({self.max_drawdown_amount})!")
            return False
            
        return True
