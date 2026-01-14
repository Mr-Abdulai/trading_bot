import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.bridge import connect_mt5, shutdown_mt5
import MetaTrader5 as mt5

def test_connection():
    print("Testing MT5 Connection...")
    if connect_mt5():
        print("Connection Successful!")
        account_info = mt5.account_info()
        if account_info:
            print(f"Account: {account_info.login}")
            print(f"Balance: {account_info.balance}")
            print(f"Equity: {account_info.equity}")
        else:
            print("Failed to get account info")
        
        shutdown_mt5()
    else:
        print("Connection Failed.")

if __name__ == "__main__":
    test_connection()
