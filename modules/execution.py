import MetaTrader5 as mt5

def execute_market_order(symbol, volume, order_type, sl_pips, tp_pips):
    """Sends a market order and handles specific MT5 return codes."""
    # Ensure symbol is selected
    if not mt5.symbol_select(symbol, True):
        print(f"Failed to select {symbol}")
        return None

    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        print(f"Failed to get info for {symbol}")
        return None
        
    point = symbol_info.point
    price = mt5.symbol_info_tick(symbol).ask if order_type == mt5.ORDER_TYPE_BUY else mt5.symbol_info_tick(symbol).bid
    
    # Calculate SL/TP prices
    # Note: For SELL order, SL is ABOVE price, TP is BELOW
    if order_type == mt5.ORDER_TYPE_BUY:
        sl = price - (sl_pips * point)
        tp = price + (tp_pips * point)
    else:
        sl = price + (sl_pips * point)
        tp = price - (tp_pips * point)

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "price": price,
        "sl": sl,
        "tp": tp,
        "magic": 123456,
        "comment": "Bot Trade - Antigravity",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_FOK, # Changed from IOC to FOK
    }

    result = mt5.order_send(request)
    
    if result is None:
        print("order_send() failed, no result returned")
        return None
        
    # Error Handling Logic
    # Error Handling Logic
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(f"❌ Order Failed: {result.comment} ({result.retcode})")
        if result.retcode == 10027:
            print("👉 HINT: Enable 'Algo Trading' in MT5 Toolkit!")
        elif result.retcode == 10030:
            print("👉 HINT: Broker does not support this Filling Mode (IOC). Trying FOK/RETURN...")
        return None
        
    print(f"✅ Order Executed: {result.order}")
    return result
