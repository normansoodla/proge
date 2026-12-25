# Topic: Stock price analysis with moving averages
# Authors: Norman Soodla, Karl Oskar Veidebaum
# Sources: yfinance, pandas and matplotlib documentation; Claude (see README)

from datetime import datetime

import matplotlib.pyplot as plt
import yfinance as yf


def load_data(ticker, start, end):
    """Download a stock's price data from Yahoo Finance for the given date range.
    Returns a pandas DataFrame, or None if no data was found or an error occurred."""

    try:
        data = yf.download(
            ticker,
            start=start,
            end=end,            # The end date itself is not included.
            auto_adjust=True,   # Adjust prices for dividends and stock splits.
            progress=True,
        )
        if data.empty:
            raise ValueError("No data found for this ticker.")
        return data
    except Exception as error:
        print("Error while loading data:", error)
        return None


def moving_average(prices, n):
    """Compute the n-day moving average of a price list.
    Returns a list of the same length; the first n-1 values are None."""

    result = []
    for i in range(len(prices)):
        if i >= n - 1:
            # Average of the last n prices up to and including day i.
            result.append(float(sum(prices[i + 1 - n:i + 1]) / n))
        else:
            # Not enough data yet; None keeps the list aligned with the prices.
            result.append(None)
    return result


def crossover_signals(long_ma, short_ma):
    """Find buy and sell signals from crossings of the long and short moving averages.
    Returns a list of the same length with values 'buy', 'sell', 'neutral' or None.

    A buy signal means the short average crossed above the long one;
    a sell signal means it crossed below."""

    signals = [None]  # Day 0 has no previous day, so no signal is possible.
    previous = None   # Position of the short MA relative to the long MA on the previous day.

    for i in range(1, len(long_ma)):
        if long_ma[i - 1] is None:
            # The long average does not exist yet, so nothing can be compared.
            signals.append(None)
            continue

        if long_ma[i - 1] > short_ma[i - 1]:
            previous = 'below'
        elif long_ma[i - 1] < short_ma[i - 1]:
            previous = 'above'
        else:
            previous = 'neutral'

        if long_ma[i] == short_ma[i]:
            # Exact equality is practically impossible with floats, but a touch
            # must not be treated as a crossing.
            signals.append('neutral')
            continue
        elif long_ma[i] > short_ma[i]:
            current = 'below'
        else:
            current = 'above'

        if previous == 'below' and current == 'above':
            signals.append('buy')
        elif previous == 'above' and current == 'below':
            signals.append('sell')
        elif previous == 'neutral':
            # Previous day was a touch: look one day further back to tell
            # a real crossing from the averages just touching.
            if current == 'below':
                if i >= 2 and long_ma[i - 2] is not None and long_ma[i - 2] > short_ma[i - 2]:
                    signals.append(None)
                else:
                    signals.append('sell')
            else:
                if i >= 2 and long_ma[i - 2] is not None and long_ma[i - 2] < short_ma[i - 2]:
                    signals.append(None)
                else:
                    signals.append('buy')
        else:
            # No crossing: the short average stayed on the same side.
            signals.append(None)

        previous = current
    return signals


def ask_ticker():
    """Ask for a stock ticker until the input is not empty. Returns it in upper case."""

    while True:
        ticker = input("Enter a stock ticker (e.g. AAPL or MSFT): ").strip().upper()
        if ticker != "":
            return ticker
        print("The input cannot be empty. Please try again.")


def ask_date(prompt):
    """Ask for a date (showing `prompt`) until it has the format YYYY-MM-DD.
    Returns the date as a string."""

    while True:
        date = input(prompt).strip()
        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date
        except ValueError:
            print("The date must have the format YYYY-MM-DD. Please try again.")


def ask_dates():
    """Ask for a start and an end date until the start is before the end.
    Returns the pair (start, end)."""

    while True:
        start = ask_date("Enter the start date (YYYY-MM-DD): ")
        end = ask_date("Enter the end date (YYYY-MM-DD): ")
        if start < end:
            return start, end
        print("The start date must be before the end date. Please try again.")


def ask_period(prompt):
    """Ask for a moving-average period until it is an integer greater than 1. Returns it."""

    while True:
        try:
            period = int(input(prompt))
            if period > 1:
                return period
            print("The period must be greater than 1. Please try again.")
        except ValueError:
            print("The period must be a whole number. Please try again.")


def ask_periods():
    """Ask for the short and long periods until the short one is smaller.
    Returns the pair (short_n, long_n)."""

    while True:
        short_n = ask_period("Enter the short moving-average period (whole number > 1, e.g. 20): ")
        long_n = ask_period("Enter the long moving-average period (whole number > 1, e.g. 50): ")
        if short_n < long_n:
            return short_n, long_n
        print("The short period must be smaller than the long period. Please try again.")


def print_results(trades, equity, equity_bh, dates):
    """Print the return and maximum drawdown of the strategy and of buy-and-hold,
    then a table of all trades with dates, prices and results."""

    print("\nResults")
    print(f"Moving-average strategy return: {total_return(equity):+.1%}")
    print(f"Buy-and-hold return: {total_return(equity_bh):+.1%}")
    print(f"Moving-average strategy max drawdown: {max_drawdown(equity):.1%}")
    print(f"Buy-and-hold max drawdown: {max_drawdown(equity_bh):.1%}")

    print("\nTrade history:")
    if len(trades) == 0:
        print("No trades in this date range.")
        return

    for n, trade in enumerate(trades, start=1):
        entry_date = dates[trade['entry']].date()  # 'entry' is a day index, not a date.
        exit_date = '(open)' if trade['exit'] is None else dates[trade['exit']].date()
        print(f"{n}. Buy: {entry_date} at {trade['entry_price']:.2f} $ | "
              f"Sell: {exit_date} at {trade['exit_price']:.2f} $ | "
              f"Result: {trade['return']:+.1%}")


def plot_results(dates, prices, short_ma, long_ma, signals, equity, equity_bh):
    """Draw two charts: the price, moving averages and signals (▲ buy, ▼ sell) on top,
    and the portfolio value of the strategy and of buy-and-hold below."""

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
    top.plot(dates, prices, label='Close')
    top.plot(dates, short_ma, label='Short MA')
    top.plot(dates, long_ma, label='Long MA')

    for i in range(len(signals)):
        if signals[i] == 'buy':
            top.scatter(dates[i], prices[i], marker='^', color='green', s=100, zorder=3)
        elif signals[i] == 'sell':
            top.scatter(dates[i], prices[i], marker='v', color='red', s=100, zorder=3)

    top.set_title('Stock price and moving averages')
    top.set_ylabel('Price ($)')
    top.legend()

    bottom.plot(dates, equity, label='Moving-average strategy')
    bottom.plot(dates, equity_bh, label='Buy-and-hold')
    bottom.set_title('Portfolio value')
    bottom.set_xlabel('Date')
    bottom.set_ylabel('Value ($)')
    bottom.legend()

    plt.tight_layout()
    plt.show()


def backtest(prices, signals, initial_capital=1000, cost=0.001):
    """Simulate trading on the signals. A trade is made at the price of the day
    after the signal (signal on day i-1 -> trade on day i), to avoid look-ahead bias.

    Returns (equity, trades): equity is the portfolio value for each day, trades is a
    list of dictionaries with keys entry, entry_price, exit, exit_price, return."""

    cash = initial_capital
    shares = 0
    equity = [initial_capital]
    trades = []
    open_trade = {}

    for i in range(1, len(prices)):
        if signals[i - 1] == 'buy' and cash > 0:
            # Buy with all available cash, paying the transaction cost.
            shares = cash * (1 - cost) / prices[i]
            cash = 0
            open_trade['entry'] = i
            open_trade['entry_price'] = prices[i]

        elif signals[i - 1] == 'sell' and shares > 0:
            # Sell all shares, paying the transaction cost.
            cash = shares * prices[i] * (1 - cost)
            shares = 0
            open_trade['exit'] = i
            open_trade['exit_price'] = prices[i]
            open_trade['return'] = open_trade['exit_price'] / open_trade['entry_price'] - 1
            trades.append(open_trade)
            open_trade = {}

        equity.append(cash + shares * prices[i])

    if open_trade != {}:
        # A position still open at the end is valued at the last price.
        open_trade['exit'] = None
        open_trade['exit_price'] = prices[-1]
        open_trade['return'] = open_trade['exit_price'] / open_trade['entry_price'] - 1
        trades.append(open_trade)
    return equity, trades


def buy_and_hold(prices, initial_capital=1000, cost=0.001, start=0):
    """Portfolio value for each day if the stock is bought on day `start` and held
    to the end. Before the purchase day the value is the initial capital."""

    equity = []
    shares = initial_capital / prices[start] * (1 - cost)
    for i in range(len(prices)):
        if i < start:
            equity.append(initial_capital)
        else:
            equity.append(shares * prices[i])
    return equity


def total_return(equity):
    """Total return over the period from an equity list, e.g. 0.4 = +40%."""

    return equity[-1] / equity[0] - 1


def max_drawdown(equity):
    """Largest drop from a previous peak. Returns a negative number (e.g. -0.2 = -20%) or 0."""

    peak = 0
    drawdown = 0
    for value in equity:
        if value > peak:
            peak = value
        current = value / peak - 1
        if current < drawdown:
            drawdown = current
    return drawdown
