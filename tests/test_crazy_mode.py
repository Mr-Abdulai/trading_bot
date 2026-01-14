import sys
import os
import time
import MetaTrader5 as mt5

# Add parent directory to path to import modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.bridge import connect_mt5
from modules.execution import execute_market_order
from modules.risk import RiskManager

def run_crazy_mode():
    print("=== 🤪 STARTING CRAZY MODE (DEMO ONLY) ===")
    print("WARNING: This will execute REAL TRADES. Ensure you are on a DEMO account.")
    print("Logic: If Close[0] > Close[1] -> BUY. If Close[0] < Close[1] -> SELL.")
    
    if not connect_mt5():
        return

    # Using EURUSD for the demo
    pair = "EURUSD"
    if not mt5.symbol_select(pair, True):
        print(f"Failed to select {pair}")
        return

    risk_manager = RiskManager()
    
    try:
        print(f"Monitoring {pair} for 60 seconds...")
        start_time = time.time()
        
        while (time.time() - start_time) < 60:
            # Get last 2 candles
            rates = mt5.copy_rates_from_pos(pair, mt5.TIMEFRAME_M1, 0, 2)
            
            if rates is not None and len(rates) == 2:
                current_close = rates[1]['close']
                prev_close = rates[0]['close']
                
                # Check for existing positions to avoid infinite spam
                positions = mt5.positions_get(symbol=pair)
                if positions:
                    print(f"Position exists. Waiting for manual close or TP...", end='\r')
                    time.sleep(1)
                    continue
                
                signal = 'NEUTRAL'
                if current_close > prev_close:
                    signal = 'BUY'
                elif current_close < prev_close:
                    signal = 'SELL'
                
                if signal != 'NEUTRAL':
                    print(f"\n🤪 CRAZY SIGNAL: {signal} (Cur: {current_close}, Prev: {prev_close})")
                    
                    # Execute
                    account_info = mt5.account_info()
                    lot_size = 0.01 # Smallest size
                    sl_pips = 5.0   # TIGHT Stop
                    tp_pips = 10.0  # TIGHT Target
                    
                    order_type = mt5.ORDER_TYPE_BUY if signal == 'BUY' else mt5.ORDER_TYPE_SELL
                    
                    print(f"🚀 Executing {pair} {signal} {lot_size} lots...")
                    execute_market_order(pair, lot_size, order_type, sl_pips, tp_pips)
                    
                    print("✅ Trade executed! Waiting 5 seconds before next scan...")
                    time.sleep(5)
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nStopping Crazy Mode...")
    
    print("\n=== CRAZY MODE ENDED ===")

if __name__ == "__main__":
    run_crazy_mode()
