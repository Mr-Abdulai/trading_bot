@echo off
TITLE Forex Bot Launcher
echo ===================================================
echo      STARTING AUTONOMOUS FOREX TRADING BOT
echo ===================================================

:: 1. Start Streamlit Dashboard (New Window)
echo [1/2] Launching Dashboard...
start "Forex Dashboard" cmd /k "streamlit run dashboard/app.py"

:: 2. Start Python Bot (Current Window)
echo [2/2] Launching Trading Bot...
echo ---------------------------------------------------
python main.py

pause
