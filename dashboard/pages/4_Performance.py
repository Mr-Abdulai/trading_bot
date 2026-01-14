import streamlit as st
import MetaTrader5 as mt5
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from utils import inject_custom_css, ensure_connection, render_sidebar

st.set_page_config(page_title="Performance", page_icon="📈", layout="wide")
inject_custom_css()
ensure_connection()
render_sidebar()

st.title("📈 Performance Analysis")

# Fetch history with buffer
from_date = datetime.now() - timedelta(days=90)
to_date = datetime.now() + timedelta(days=1)

history = mt5.history_deals_get(from_date, to_date)

if history:
    df = pd.DataFrame(list(history), columns=history[0]._asdict().keys())
    df = df[df['entry'] == 1] # Closed trades
    
    if not df.empty:
        # Metrics
        total_profit = df['profit'].sum()
        total_trades = len(df)
        wins = df[df['profit'] > 0]
        losses = df[df['profit'] < 0]
        
        win_rate = (len(wins) / total_trades) * 100 if total_trades > 0 else 0
        profit_factor = abs(wins['profit'].sum() / losses['profit'].sum()) if not losses.empty and losses['profit'].sum() != 0 else 0
        
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Net Profit", f"${total_profit:,.2f}")
        c2.metric("Total Trades", total_trades)
        c3.metric("Win Rate", f"{win_rate:.1f}%")
        c4.metric("Profit Factor", f"{profit_factor:.2f}")
        
        st.divider()
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Cumulative PnL")
            df['cumulative'] = df['profit'].cumsum()
            df['time'] = pd.to_datetime(df['time'], unit='s')
            st.line_chart(df, x='time', y='cumulative')
            
        with col2:
            st.subheader("Profit Distribution")
            fig = px.histogram(df, x="profit", nbins=20, template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Not enough data for analysis.")
else:
    st.info("No trading history.")
