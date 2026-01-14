import sys
import os
import pandas as pd
# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.bridge import connect_mt5, shutdown_mt5
from modules.data import DataFetcher
import MetaTrader5 as mt5

def test_data_pipeline():
    # Attempt to connect using secrets or default
    if not connect_mt5():
        print("Cannot run data test without connection.")
        return

    fetcher = DataFetcher()
    # Ensure EURUSD is selected in Market Watch for data to be available
    symbol = "EURUSD"
    selected = mt5.symbol_select(symbol, True)
    if not selected:
        print(f"Failed to select {symbol}")
        # Try another one if EURUSD fails? 
        # But for now let's hope it works or user configures it.
    
    print(f"Fetching 100 bars of {symbol} M15 data...")
    df = fetcher.get_historical_data(symbol, mt5.TIMEFRAME_M15, 100)
    
    if df is not None:
        print(f"Data Shape: {df.shape}")
        print("First 5 rows:")
        print(df.head())
        
        # Integrity Check
        if df.isnull().values.any():
             print("FAILURE: Data contains NaN values!")
        else:
             print("SUCCESS: No NaNs found.")
             
        # Timestamp check
        if not df.empty:
            latest_time = df['time'].iloc[-1]
            print(f"Latest Bar Time: {latest_time}")
        
    else:
        print("Failed to fetch historical data.")

    shutdown_mt5()

if __name__ == "__main__":
    test_data_pipeline()
