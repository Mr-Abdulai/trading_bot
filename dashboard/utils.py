import streamlit as st
import MetaTrader5 as mt5
import json
import os
import sys

# Load Paths
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config', 'settings.json')
ALL_PAIRS = ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF", "NZDUSD"]

# Add bridge to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from modules.bridge import connect_mt5

def inject_custom_css():
    st.markdown("""
    <style>
        /* IMPORT FONT */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
        
        /* GLOBAL RESET */
        html, body, [class*="css"]  {
            font-family: 'Inter', sans-serif;
            font-size: 16px;
        }
        
        /* THEME VARIABLES */
        :root {
            --primary: #00C853;
            --secondary: #2979FF;
            --bg-dark: #0E1117;
            --card-bg: #161B22;
            --text-color: #E6E6E6;
        }

        /* SIDEBAR STYLING */
        section[data-testid="stSidebar"] {
            background-color: #12141C;
            border-right: 1px solid #2D313A;
        }
        
        /* Navigation Links Styling (Targeting Streamlit's nav elements) */
        div[data-testid="stSidebarNav"] li div a {
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            border-radius: 5px;
            padding: 8px 12px;
            transition: all 0.2s ease;
        }
        div[data-testid="stSidebarNav"] li div a:hover {
            background-color: rgba(255, 255, 255, 0.05);
            color: var(--primary);
        }

        /* HEADER & TITLES */
        h1, h2, h3 {
            font-weight: 700;
            letter-spacing: -0.5px;
            color: white;
            text-shadow: 0 2px 4px rgba(0,0,0,0.5);
        }
        
        /* CARD COMPONENT (Glassmorphism) */
        .pair-card {
            background: linear-gradient(145deg, #1A1D26 0%, #15171E 100%);
            border: 1px solid #2D313A;
            border-left: 4px solid var(--primary);
            border-radius: 12px;
            padding: 18px;
            margin-bottom: 16px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            animation: fadeIn 0.5s ease-out;
        }
        .pair-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(0,0,0,0.3);
            border-color: var(--primary);
        }
        .pair-card.paused {
            border-left-color: #FFAB00;
            opacity: 0.7;
        }
        
        /* METRICS (Dashboard Widgets) */
        div[data-testid="stMetric"] {
            background-color: #1A1D26;
            border: 1px solid #2D313A;
            border-radius: 10px;
            padding: 16px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        div[data-testid="stMetric"] label {
            font-size: 0.85rem;
            color: #8B949E;
            font-weight: 500;
        }
        div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
            font-size: 1.8rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        
        /* BUTTONS */
        button {
            border-radius: 6px !important;
            font-weight: 600 !important;
            transition: all 0.2s !important;
        }
        button:hover {
            transform: scale(1.02);
        }
        
        /* DATAFRAMES */
        div[data-testid="stDataFrame"] {
            border: 1px solid #2D313A;
            border-radius: 8px;
            overflow: hidden;
        }
        
        /* ANIMATIONS */
        @keyframes fadeIn {
            0% { opacity: 0; transform: translateY(10px); }
            100% { opacity: 1; transform: translateY(0); }
        }
        
    </style>
    """, unsafe_allow_html=True)

def load_settings():
    try:
        with open(SETTINGS_PATH, 'r') as f:
            data = json.load(f)
            if "pairs" not in data: data["pairs"] = ["EURUSD"]
            if "paused_pairs" not in data: data["paused_pairs"] = []
            return data
    except:
        return {"pairs": ["EURUSD"], "paused_pairs": [], "max_pairs": 3}

def save_settings(new_settings):
    with open(SETTINGS_PATH, 'w') as f:
        json.dump(new_settings, f, indent=4)

def ensure_connection():
    if not mt5.terminal_info():
        if not connect_mt5():
            return False
    if mt5.account_info() is None:
        return connect_mt5()
    return True

def render_sidebar():
    # Helper to show connection status on all pages if needed
    with st.sidebar:
        if mt5.terminal_info():
            st.markdown("""
<div style='background: rgba(0, 200, 83, 0.2); padding: 10px; border-radius: 8px; border: 1px solid #00C853; text-align: center; color: #00C853; font-weight: bold;'>
    🟢 ONLINE
</div>
""", unsafe_allow_html=True)
        else:
            st.markdown("""
<div style='background: rgba(255, 23, 68, 0.2); padding: 10px; border-radius: 8px; border: 1px solid #FF1744; text-align: center; color: #FF1744; font-weight: bold;'>
    🔴 OFFLINE
</div>
""", unsafe_allow_html=True)
        st.divider()
