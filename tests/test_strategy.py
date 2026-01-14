import sys
import os
import pandas as pd
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from modules.strategy import MovingAverageStrategy

def test_strategy_logic():
    print("Testing Strategy Logic...")
    
    # Create synthetic data for a Bullish Crossover
    # Long Window = 5, Short Window = 2 for testing
    strategy = MovingAverageStrategy(short_window=2, long_window=5)
    
    # Prices: Flat then spike
    # Index 0-4: 100
    # Index 5: 110
    prices = [100.0] * 5 + [110.0]
    # SMA_5 at index 4 = 100. SMA_2 at index 4 = 100.
    # SMA_5 at index 5 = (100*4 + 110)/5 = 510/5 = 102.
    # SMA_2 at index 5 = (100+110)/2 = 105.
    # Short (105) > Long (102). Previous (100) == (100).
    # Expected: BUY
    
    df = pd.DataFrame({'close': prices})
    signal = strategy.generate_signal(df)
    print(f"Test 1 (Expected BUY): {signal}")
    
    if signal == 'BUY':
        print("PASS: Bullish Crossover detected.")
    else:
        print("FAIL: Bullish Crossover not detected.")

if __name__ == "__main__":
    test_strategy_logic()
