import sys
import os
import time
import MetaTrader5 as mt5

# Add path to modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from modules.bridge import connect_mt5

def test_trade_lifecycle():
    print("=== MANUAL TRADE VERIFICATION START ===")
    
    # 1. Connect
    if not connect_mt5():
        print("❌ Connection Failed")
        return

    symbol = "EURUSD"
    lot = 0.01
    
    # 2. Check Symbol
    if not mt5.symbol_select(symbol, True):
        print(f"❌ Failed to select {symbol}")
        return

    # 3. GET ASK PRICE
    tick = mt5.symbol_info_tick(symbol)
    if not tick:
        print("❌ Failed to get tick")
        return
    
    ask_price = tick.ask
    print(f"✅ Quote Received: {symbol} Ask={ask_price}")

    # 4. SEND BUY ORDER
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_BUY,
        "price": ask_price,
        "sl": 0.0,
        "tp": 0.0,
        "deviation": 20,
        "magic": 123456,
        "comment": "TEST TRADE",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK,
    }

    print("⏳ Sending BUY Order...")
    result = mt5.order_send(request)
    
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(f"❌ Order Failed: {result.retcode} - {result.comment}")
        return
        
    print(f"✅ Order Executed! Ticket: {result.order}")
    
    # 5. WAIT 5 SECONDS
    print("⏳ Waiting 5 seconds to verify position...")
    time.sleep(5)
    
    # 6. CHECK POSITIONS
    positions = mt5.positions_get(ticket=result.order)
    if not positions:
        # Try fetching by symbol if specific ticket query fails logic
        positions = mt5.positions_get(symbol=symbol)
        
    if positions:
        print(f"✅ Position Confirmed Open: Profit={positions[0].profit}")
        
        # 7. CLOSE POSITION
        print("⏳ Closing Position...")
        pos = positions[0]
        
        # Determine Close Price (Bid for Buy)
        tick = mt5.symbol_info_tick(symbol)
        close_price = tick.bid
        
        close_request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": pos.symbol,
            "volume": pos.volume,
            "type": mt5.ORDER_TYPE_SELL, # Opposite of Buy
            "position": pos.ticket,
            "price": close_price,
            "deviation": 20,
            "magic": 123456,
            "comment": "TEST CLOSE",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_FOK,
        }
        
        close_result = mt5.order_send(close_request)
        if close_result.retcode == mt5.TRADE_RETCODE_DONE:
             print(f"✅ Position Closed! Ticket: {close_result.order}")
        else:
             print(f"❌ Close Failed: {close_result.comment}")

    else:
        print("❌ Position not found (was it triggered?)")

    print("\n=== VERIFICATION COMPLETE ===")
    mt5.shutdown()

if __name__ == "__main__":
    test_trade_lifecycle()
