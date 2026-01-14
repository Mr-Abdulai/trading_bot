import pandas as pd
import pandas_ta as ta
from abc import ABC, abstractmethod

class Strategy(ABC):
    @abstractmethod
    def generate_signal(self, df):
        """
        Analyzes the dataframe and returns a signal.
        :param df: pandas DataFrame with OHLCV data
        :return: signal ('BUY', 'SELL', 'NEUTRAL')
        """
        pass

class MovingAverageStrategy(Strategy):
    def __init__(self, short_window=10, long_window=50):
        self.short_window = short_window
        self.long_window = long_window

    def generate_signal(self, df):
        if df is None or df.empty:
            return 'NEUTRAL'
        
        # Calculate moving averages
        # Note: We need enough data for the long window
        if len(df) < self.long_window:
             return 'NEUTRAL'

        # Create a copy to avoid SettingWithCopyWarning if slice is passed
        df_calc = df.copy()
        
        df_calc['sma_short'] = df_calc['close'].rolling(window=self.short_window).mean()
        df_calc['sma_long'] = df_calc['close'].rolling(window=self.long_window).mean()
             
        current = df_calc.iloc[-1]
        previous = df_calc.iloc[-2]
        
        # 1. Bullish Crossover: Short crosses above Long
        # Previous: Short <= Long (or close)
        # Current: Short > Long
        if previous['sma_short'] <= previous['sma_long'] and current['sma_short'] > current['sma_long']:
            return 'BUY'
            
        # 2. Bearish Crossover: Short crosses below Long
        # Previous: Short >= Long
        # Current: Short < Long
        if previous['sma_short'] >= previous['sma_long'] and current['sma_short'] < current['sma_long']:
            return 'SELL'
            
        return 'NEUTRAL'

class MacdTrendStrategy(Strategy):
    def __init__(self, fast=12, slow=26, signal=9, ema_trend=200, atr_period=14):
        self.fast = fast
        self.slow = slow
        self.signal_span = signal
        self.ema_trend = ema_trend
        self.atr_period = atr_period

    def generate_signal(self, df):
        if df is None or len(df) < self.ema_trend:
            return 'NEUTRAL'
        
        df_c = df.copy()
        
        # Calculate Indicators
        # MACD
        df_c.ta.macd(close='close', fast=self.fast, slow=self.slow, signal=self.signal_span, append=True)
        # macd columns: MACD_12_26_9, MACDh_12_26_9, MACDs_12_26_9
        # We need to handle dynamic column names if params change, but ta lib usually standardizes or returns a specific order
        # Accessing by column name is safer, assuming default params:
        macd_col = f'MACD_{self.fast}_{self.slow}_{self.signal_span}'
        signal_col = f'MACDs_{self.fast}_{self.slow}_{self.signal_span}'
        
        # EMA Trend
        df_c['ema_trend'] = df_c.ta.ema(close='close', length=self.ema_trend)
        
        current = df_c.iloc[-1]
        previous = df_c.iloc[-2]
        
        # Ensure calculated columns exist (MACD might return NaN at start)
        if pd.isna(current[macd_col]) or pd.isna(current['ema_trend']):
            return 'NEUTRAL'

        # TREND FILTER
        # BULLISH: Price > EMA 200
        # BEARISH: Price < EMA 200
        price = current['close']
        trend = current['ema_trend']
        
        # SIGNAL LOGIC (Crossover)
        # Bullish: MACD crosses ABOVE Signal
        macd_now = current[macd_col]
        sig_now = current[signal_col]
        macd_prev = previous[macd_col]
        sig_prev = previous[signal_col]
        
        cross_up = macd_prev <= sig_prev and macd_now > sig_now
        cross_down = macd_prev >= sig_prev and macd_now < sig_now
        
        if cross_up and price > trend:
            return 'BUY'
            
        if cross_down and price < trend:
            return 'SELL'
            
        # Debug / Heartbeat (Optional: Comment out to reduce noise)
        # print(f"   [Analysis] {price:.5f} vs EMA {trend:.5f} | MACD: {macd_now:.6f}/{sig_now:.6f}", end='\r')
            
        return 'NEUTRAL'

    def get_dynamic_stops(self, df):
        """
        Calculates SL/TP based on ATR.
        Returns: (sl_pips, tp_pips)
        """
        if df is None or len(df) < self.atr_period:
            return 20, 40 # Default fallback
            
        df_c = df.copy()
        df_c['atr'] = df_c.ta.atr(length=self.atr_period)
        current_atr = df_c['atr'].iloc[-1]
        
        if pd.isna(current_atr):
            return 20, 40
            
        # Convert ATR (Price Difference) to Pips
        # Assuming standard lots where 0.0001 is a pip (for non-JPY)
        # We need a robust way to determine Pip size. 
        # For simplicity in this logic, we return PRICE DELTAS, not Pips, 
        # OR we assume the caller handles Pip conversion.
        # Let's return PIPS. Approx 0.0001 = 1 Pip.
        
        # Check if JPY (price ~ 150.00) or Standard (price ~ 1.0000)
        price = df_c['close'].iloc[-1]
        pip_size = 0.01 if price > 50 else 0.0001
        
        atr_pips = current_atr / pip_size
        
        sl_pips = atr_pips * 1.5
        tp_pips = atr_pips * 2.0
        
        return round(sl_pips, 1), round(tp_pips, 1)
