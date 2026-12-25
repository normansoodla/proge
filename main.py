# Topic: Stock price analysis with moving averages
# Authors: Norman Soodla, Karl Oskar Veidebaum
# Sources: yfinance, pandas and matplotlib documentation; Claude (see README)

from functions import (load_data, moving_average, crossover_signals, ask_ticker, ask_dates,
                       ask_periods, print_results, plot_results, backtest, buy_and_hold)


def main():
    """Ask for inputs, download the data, compute the signals and the backtest,
    and show the results and a chart."""

    ticker = ask_ticker()
    start, end = ask_dates()

    data = load_data(ticker, start, end)
    if data is None:
        return  # Stop if the download failed.

    prices = data["Close"].squeeze().tolist()  # Closing prices as a list.
    short_n, long_n = ask_periods()

    if len(prices) <= long_n:
        print("Not enough data. Choose a longer date range or a shorter period.")
        return

    short_ma = moving_average(prices, short_n)
    long_ma = moving_average(prices, long_n)

    signals = crossover_signals(long_ma, short_ma)

    signal_found = False
    for i, signal in enumerate(signals):
        date = data.index[i].strftime('%Y-%m-%d')
        if signal == "buy":
            print(f"{date}: Buy")
            signal_found = True
        elif signal == "sell":
            print(f"{date}: Sell")
            signal_found = True

    if not signal_found:
        print("No signals found in this date range.")

    equity, trades = backtest(prices, signals)
    # Buy-and-hold starts on the first day the strategy can give a signal.
    equity_bh = buy_and_hold(prices, start=long_n - 1)

    print_results(trades, equity, equity_bh, data.index)
    plot_results(data.index, prices, short_ma, long_ma, signals, equity, equity_bh)


if __name__ == "__main__":
    main()
