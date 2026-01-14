import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.risk import RiskManager
from modules.execution import execute_market_order
from modules.bridge import connect_mt5, shutdown_mt5
import MetaTrader5 as mt5

def test_risk_execution():
    print("Testing Risk Manager...")
    risk = RiskManager()
    
    # Test Lot Calc
    equity = 10000
    risk_percent = 1.0 # $100
    sl_pips = 20
    pip_value = 10 # Standard lot pip value approx $10
    
    # Lot = 100 / (20 * 10) = 100 / 200 = 0.5
    lot = risk.calculate_lot_size(equity, risk_percent, sl_pips, pip_value)
    print(f"Calculated Lot Size: {lot} (Expected: 0.5)")
    
    if lot == 0.5:
        print("Risk Calculation PASS")
    else:
        print(f"Risk Calculation FAIL: {lot}")

    print("\nTesting Execution Handling...")
    if connect_mt5():
        # Attempt a trade with huge volume to force error (Safety Test)
        symbol = "EURUSD"
        
        # NOTE: 1000.0 lots is likely way too big for most accounts, ensuring failure
        res = execute_market_order(symbol, 1000.0, mt5.ORDER_TYPE_BUY, 50, 50)
        
        if res:
            # We expect failure due to money or volume limits
            expected_codes = [
                mt5.TRADE_RETCODE_NO_MONEY, 
                10014, # Invalid volume
                10027, # Auto trading disabled
            ]
            
            if res.retcode in expected_codes:
                 print(f"PASS: System correctly rejected invalid/huge trade with code {res.retcode}.")
            elif res.retcode == mt5.TRADE_RETCODE_DONE:
                 print("WARNING: Trade actually executed! (Did you use a Demo account?)")
            else:
                 print(f"Review Result: {res.retcode}")
        else:
             print("Execution function returned None (connection issue or logic error)")
             
        shutdown_mt5()

if __name__ == "__main__":
    test_risk_execution()
