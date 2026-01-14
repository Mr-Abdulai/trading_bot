import time
import sys
import os
from modules.bridge import connect_mt5, shutdown_mt5
from modules.data import DataFetcher
from modules.strategy import MacdTrendStrategy
from modules.risk import RiskManager
from modules.execution import execute_market_order
import MetaTrader5 as mt5

def main():
    print("=== Autonomous Forex Bot Starting ===")
    
    # 1. Connect
    if not connect_mt5():
        print("Fatal Error: Could not connect to MT5.")
        sys.exit(1)
        
    # 2. Init Modules
    fetcher = DataFetcher()
    # Strategy and RiskManager will be initialized later with correct settings 
    
    # Load initial settings
    import json
    settings_path = os.path.join(os.path.dirname(__file__), 'config', 'settings.json')
    
    def get_active_pairs():
        try:
            with open(settings_path, 'r') as f:
                data = json.load(f)
                pairs = data.get("pairs", [])
                # Filter out paused pairs
                paused = data.get("paused_pairs", [])
                active = [p for p in pairs if p not in paused]
                return active if active else []
        except:
             return []
    # Startup Checks
    if not mt5.initialize():
        if not connect_mt5():
            print("❌ Initial Connection Failed")
            return

    # Check Algo Trading Permission
    term_info = mt5.terminal_info()
    if not term_info.trade_allowed:
        print("\n" + "="*50)
        print("❌ CRITICAL ERROR: ALGO TRADING IS DISABLED!")
        print("👉 Please click the 'Algo Trading' button in MT5 Toolbar to ENABLE it.")
        print("   (It should be Green ▶️, not Red ⏹️)")
        print("="*50 + "\n")
        time.sleep(5) # Give time to read

    print("Bot Started. Monitoring active pairs...")
    timeframe = mt5.TIMEFRAME_M15
    
    # Initialize Modules
    data_engine = DataFetcher()
    strategy = MacdTrendStrategy() # Using new Advanced Strategy
    risk_manager = RiskManager()
    
    try:
        while True:
            # Reload settings every loop to pick up dashboard changes
            active_pairs = get_active_pairs()
            print(f"Active Pairs: {active_pairs}                                     ", end='\r')
            
            if not active_pairs:
                print("No pairs selected. Sleeping...", end='\r')
                time.sleep(5)
                continue

            for pair in active_pairs:
                # 1. Fetch Data
                df = data_engine.get_historical_data(pair, timeframe, n=300)
                
                # Check for dataframe validity
                if df is None or df.empty:
                    continue
                    
                # 2. Analyze
                signal = strategy.generate_signal(df)
                
                if signal != 'NEUTRAL':
                    tick = mt5.symbol_info_tick(pair)
                    if tick is None:
                        continue
                        
                    print(f"\n[{pair}] Signal Detected: {signal} at {tick.time}")
                    
                    # 3. Check Risk Safeguards
                    if risk_manager.check_safeguards(mt5.account_info(), tick):
                        # 4. Check Existing Positions (Avoid stacking)
                        positions = mt5.positions_get(symbol=pair)
                        
                        if positions is None or len(positions) == 0:
                            # 5. Execute
                            balance = mt5.account_info().balance
                            sl_pips, tp_pips = strategy.get_dynamic_stops(df)
                            
                            # Calc Lot Size
                            lot_size = risk_manager.calculate_lot_size(balance, risk_percent=1.0, sl_pips=sl_pips)
                            
                            print(f"🚀 Executing {pair} {signal} | Lot: {lot_size} | SL: {sl_pips} | TP: {tp_pips}")
                            
                            order_type = mt5.ORDER_TYPE_BUY if signal == 'BUY' else mt5.ORDER_TYPE_SELL
                            execute_market_order(pair, lot_size, order_type, sl_pips, tp_pips)
                        else:
                            print(f"Signal active for {pair} but position already exists. Skipping.")
            
            time.sleep(1) # Loop Delay
            
    except KeyboardInterrupt:
        print("\nStopping Bot...")
    finally:
        shutdown_mt5()

if __name__ == "__main__":
    main()
