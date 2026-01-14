import streamlit as st
import MetaTrader5 as mt5
import time
from utils import inject_custom_css, load_settings, save_settings, ensure_connection, render_sidebar, ALL_PAIRS

st.set_page_config(page_title="Portfolio", page_icon="💼", layout="wide")
inject_custom_css()
ensure_connection()
render_sidebar()

st.title("💼 Active Portfolio")

settings = load_settings()
active_pairs = settings.get("pairs", [])
paused_pairs = settings.get("paused_pairs", [])

# 1. Add Pair Section
with st.expander("➕ Add New Pair"):
    c1, c2 = st.columns([3, 1])
    # Filter available
    available = [p for p in ALL_PAIRS if p not in active_pairs and p not in paused_pairs]
    
    new_pair = c1.selectbox("Select Pair", ["Select..."] + available, label_visibility="collapsed")
    if c2.button("Add Pair", use_container_width=True):
        if new_pair != "Select...":
             if len(active_pairs) + len(paused_pairs) < settings.get("max_pairs", 3):
                if mt5.symbol_select(new_pair, True):
                    active_pairs.append(new_pair)
                    settings['pairs'] = active_pairs
                    save_settings(settings)
                    st.success(f"Added {new_pair}")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Symbol not found.")
             else:
                 st.error("Max Pairs Reached.")

st.divider()

# 2. Pair Cards
all_managed = [(p, 'active') for p in active_pairs] + [(p, 'paused') for p in paused_pairs]

if not all_managed:
    st.info("No pairs in portfolio.")

cols = st.columns(3)
for i, (pair, status) in enumerate(all_managed):
    with cols[i % 3]:
        border_color = "#4CAF50" if status == 'active' else "#FFC107"
        bg_color = "#1E1E1E"
        
        st.markdown(f"""
<div style="border: 1px solid #444; border-left: 5px solid {border_color}; background-color: {bg_color}; padding: 15px; border-radius: 8px; margin-bottom: 10px;">
    <h3>{pair}</h3>
    <p style='color:#888; font-size:14px; margin:0;'>State: <b>{status.upper()}</b></p>
</div>
""", unsafe_allow_html=True)
        
        tick = mt5.symbol_info_tick(pair)
        if tick:
            st.caption(f"Bid: {tick.bid:.5f} | Ask: {tick.ask:.5f}")
        
        b1, b2 = st.columns(2)
        if status == 'active':
            if b1.button("⏸️ Pause", key=f"p_{pair}"):
                active_pairs.remove(pair)
                paused_pairs.append(pair)
                settings['pairs'] = active_pairs
                settings['paused_pairs'] = paused_pairs
                save_settings(settings)
                st.rerun()
        else:
            if b1.button("▶️ Resume", key=f"r_{pair}"):
                paused_pairs.remove(pair)
                active_pairs.append(pair)
                settings['pairs'] = active_pairs
                settings['paused_pairs'] = paused_pairs
                save_settings(settings)
                st.rerun()
                
        if b2.button("🗑️ Remove", key=f"d_{pair}"):
            if status == 'active': active_pairs.remove(pair)
            else: paused_pairs.remove(pair)
            settings['pairs'] = active_pairs
            settings['paused_pairs'] = paused_pairs
            save_settings(settings)
            st.rerun()

# Removed auto-refresh loop to improve button responsiveness
# time.sleep(2)
# st.rerun()
