import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime

class DataFetcher:
    def get_historical_data(self, symbol, timeframe, n=100):
        """
        Fetches historical OHLCV data.
        :param symbol: str, e.g., "EURUSD"
        :param timeframe: mt5.TIMEFRAME_* constant
        :param n: int, number of bars to fetch
        :return: pd.DataFrame or None
        """
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, n)
        if rates is None or len(rates) == 0:
            print(f"Error fetching data for {symbol}: {mt5.last_error()}")
            return None
        
        df = pd.DataFrame(rates)
        # Convert timestamp to datetime
        df['time'] = pd.to_datetime(df['time'], unit='s')
        
        # MT5 returns columns: time, open, high, low, close, tick_volume, spread, real_volume
        # We might want to set time as index
        # df.set_index('time', inplace=True)
        return df

    def get_latest_tick(self, symbol):
        """Fetches the latest tick data."""
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
             print(f"Error fetching tick for {symbol}: {mt5.last_error()}")
             return None
        return tick
