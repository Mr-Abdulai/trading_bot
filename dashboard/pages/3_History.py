import streamlit as st
import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timedelta
from utils import inject_custom_css, ensure_connection, render_sidebar

st.set_page_config(page_title="History", page_icon="📜", layout="wide")
inject_custom_css()
ensure_connection()
render_sidebar()

st.title("📜 Trade History")

# Date Filter
c1, c2 = st.columns([3, 1])
days = c1.slider("Lookback Days", 1, 90, 30)

if c2.button("🔄 Refresh Data"):
    st.rerun()

# Fetch history with buffer for Server Timezone differences
from_date = datetime.now() - timedelta(days=days)
to_date = datetime.now() + timedelta(days=1) 

history = mt5.history_deals_get(from_date, to_date)

if history:
    df = pd.DataFrame(list(history), columns=history[0]._asdict().keys())
    
    # Filter closed deals (entry=1 usually means Out)
    df_closed = df[df['entry'] == 1].copy()
    
    
    if not df_closed.empty:
        df_closed['time'] = pd.to_datetime(df_closed['time'], unit='s')
        
        # Invert logic for Closed Deals (Entry=Out)
        # If we Sold to Close (Type 1), it was a BUY position.
        # If we Bought to Close (Type 0), it was a SELL position.
        df_closed['type'] = df_closed['type'].apply(lambda x: 'BUY 🟢' if x == 1 else 'SELL 🔴')
        
        st.dataframe(
            df_closed[['time', 'symbol', 'type', 'volume', 'price', 'profit', 'comment']].sort_values('time', ascending=False)
            .style.format({'profit': '${:.2f}'}),
            use_container_width=True,
            height=600
        )
    else:
        st.info("No closed trades in this period.")
else:
    st.info("No history found.")
