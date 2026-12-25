# Topic: Stock price analysis with moving averages
# Authors: Norman Soodla, Karl Oskar Veidebaum
# Sources: yfinance, pandas and matplotlib documentation; Claude (see README)

from functions import backtest

prices = [10, 10, 10, 12, 12, 15, 15, 14, 14, 14]


def approx(a, b, tolerance=0.01):
    """Check whether two floats differ by less than `tolerance`."""
    return abs(a - b) < tolerance


def test_single_trade():
    """Test the backtest with one buy and one sell and no transaction costs."""

    signals = [None] * 10
    signals[2] = 'buy'
    signals[6] = 'sell'
    equity, trades = backtest(prices, signals, cost=0)

    assert len(equity) == len(prices)            # Equity curve is as long as the price list.
    assert approx(equity[5], 1250)               # After buying, equity moves with the price.
    assert approx(equity[-1], 1166.67)           # Final capital is correct.
    assert len(trades) == 1                      # Exactly one trade.
    assert trades[0]["entry"] == 3               # Trades happen the day after the signal (2 -> 3, 6 -> 7).
    assert trades[0]["exit"] == 7
    assert approx(trades[0]["return"], 0.1667, 0.0001)  # 14 / 12 - 1 = 0.1667


if __name__ == "__main__":
    test_single_trade()
    print("All tests passed.")
