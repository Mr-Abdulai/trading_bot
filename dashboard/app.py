import streamlit as st
import MetaTrader5 as mt5
import time
from datetime import datetime, timedelta
from utils import inject_custom_css, ensure_connection, render_sidebar

st.set_page_config(page_title="Account Info", page_icon="🏦", layout="wide")
inject_custom_css()

# Init
if not ensure_connection():
    st.error("🚨 Connection Failed. Check Bridge.")
    st.stop()

# Sidebar
render_sidebar()

st.title("🏦 Account Overview")

account_info = mt5.account_info()
if account_info:
    # Calculate Daily & All Time Realized PnL
    now = datetime.now()
    today_start = datetime(now.year, now.month, now.day)
    future_buffer = now + timedelta(days=1)
    
    # Daily
    deals_today = mt5.history_deals_get(today_start, future_buffer)
    daily_pnl = sum(d.profit for d in deals_today if d.entry == mt5.DEAL_ENTRY_OUT) if deals_today else 0.0
    
    # All Time (Approx from 2020)
    deals_all = mt5.history_deals_get(datetime(2020, 1, 1), future_buffer)
    total_pnl = sum(d.profit for d in deals_all if d.entry == mt5.DEAL_ENTRY_OUT) if deals_all else 0.0

    # Top Row Metrics
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("💰 Balance", f"${account_info.balance:,.2f}")
    c2.metric("📈 Equity", f"${account_info.equity:,.2f}")
    c3.metric("🌊 Floating PnL", f"${account_info.profit:,.2f}", delta_color="normal")
    c4.metric("📅 Daily PnL", f"${daily_pnl:,.2f}", delta=f"{daily_pnl:,.2f}", delta_color="normal")
    c5.metric("🏆 All Time PnL", f"${total_pnl:,.2f}", delta=f"{total_pnl:,.2f}", delta_color="normal")

    st.markdown("---")
    
    # Detailed Stats
    st.subheader("📊 Statistics")
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Leverage", f"1:{account_info.leverage}")
    d2.metric("Margin Used", f"${account_info.margin:,.2f}")
    d3.metric("Free Margin", f"${account_info.margin_free:,.2f}")
    d4.metric("Margin Level", f"{account_info.margin_level:.1f}%")

    st.success(f"Logegd in as: **{account_info.name}** (#{account_info.login}) on **{account_info.server}**")
    
else:
    st.warning("Could not fetch account info.")

# Auto Refresh
time.sleep(5)
st.rerun()
