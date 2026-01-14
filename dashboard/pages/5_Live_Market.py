import streamlit as st
import MetaTrader5 as mt5
import time
from utils import inject_custom_css, load_settings, ensure_connection, render_sidebar

st.set_page_config(page_title="Live Market", page_icon="📡", layout="wide")
inject_custom_css()
ensure_connection()
render_sidebar()

st.title("📡 Live Market Watch")
st.caption("Real-time tick data streaming. (Low Latency Mode)")

settings = load_settings()
active_pairs = settings.get("pairs", [])
paused_pairs = settings.get("paused_pairs", [])
all_display = active_pairs + paused_pairs

if not all_display:
    st.info("No active pairs to monitor.")
    st.stop()

# create placeholders
placeholders = {}
cols = st.columns(3)

for i, pair in enumerate(all_display):
    with cols[i % 3]:
        placeholders[pair] = st.empty()

# High-Frequency Loop
while True:
    for pair in all_display:
        tick = mt5.symbol_info_tick(pair)
        if tick:
            # Determine color based on spread/move (simple aesthetic)
            spread = (tick.ask - tick.bid)
            status = "PAUSED" if pair in paused_pairs else "ACTIVE"
            color = "#FFC107" if pair in paused_pairs else "#00C853"
            
            with placeholders[pair].container():
                st.markdown(f"""
<div style="border: 1px solid #333; background-color: #1A1C24; border-radius: 12px; padding: 15px; margin-bottom: 20px; border-top: 3px solid {color}; box-shadow: 0 4px 6px rgba(0,0,0,0.2);">
    <div style="display:flex; justify-content:space-between; align-items:center;">
        <h3 style="margin:0; text-shadow:none;">{pair}</h3>
        <span style="font-size:10px; background:{color}20; color:{color}; padding:2px 6px; border-radius:4px;">{status}</span>
    </div>
    <div style="display:flex; justify-content:space-between; margin-top:10px; font-family:monospace;">
        <div style="text-align:center;">
            <div style="color:#888; font-size:12px;">BID</div>
            <div style="color:#FF5252; font-size:18px; font-weight:bold;">{tick.bid:.5f}</div>
        </div>
            <div style="text-align:center;">
            <div style="color:#888; font-size:12px;">SPREAD</div>
            <div style="color:#FFF; font-size:14px;">{spread:.5f}</div>
        </div>
        <div style="text-align:center;">
            <div style="color:#888; font-size:12px;">ASK</div>
            <div style="color:#69F0AE; font-size:18px; font-weight:bold;">{tick.ask:.5f}</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)
    
    time.sleep(0.1) # 100ms refresh rate
