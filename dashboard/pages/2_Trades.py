import streamlit as st
import MetaTrader5 as mt5
import pandas as pd
import time
from utils import inject_custom_css, ensure_connection, render_sidebar

st.set_page_config(page_title="Active Trades", page_icon="⚡", layout="wide")
inject_custom_css()
ensure_connection()
render_sidebar()

st.title("⚡ Active Positions")

positions = mt5.positions_get()
if positions:
    df = pd.DataFrame(list(positions), columns=positions[0]._asdict().keys())
    
    # Process
    display_cols = ['ticket', 'symbol', 'type', 'volume', 'price_open', 'price_current', 'profit', 'sl', 'tp']
    df_show = df[display_cols].copy()
    df_show['type'] = df_show['type'].apply(lambda x: 'BUY 🟢' if x == 0 else 'SELL 🔴')
    
    st.dataframe(
        df_show.style.background_gradient(subset=['profit'], cmap='RdYlGn'),
        use_container_width=True,
        height=500
    )
    
    st.divider()
    if st.button("🚨 CLOSE ALL POSITIONS", type="primary"):
        for pos in positions:
            op = mt5.ORDER_TYPE_SELL if pos.type == mt5.ORDER_TYPE_BUY else mt5.ORDER_TYPE_BUY
            price = mt5.symbol_info_tick(pos.symbol).bid if op == mt5.ORDER_TYPE_SELL else mt5.symbol_info_tick(pos.symbol).ask
            mt5.order_send({
                "action": mt5.TRADE_ACTION_DEAL,"symbol": pos.symbol,"volume": pos.volume,
                "type": op,"position": pos.ticket,"price": price
            })
        st.success("All positions closed.")
        time.sleep(1)
        st.rerun()

else:
    st.info("No Active Trades.")

time.sleep(2)
st.rerun()
