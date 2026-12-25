# Moving-Average Crossover Backtester

A Python program that analyses historical stock prices with moving averages, finds buy and sell signals from their crossings, and backtests the resulting strategy against buy-and-hold.

Originally built as a course project for *Programmeerimine* (LTAT.03.001) at the University of Tartu, autumn 2026.

## What it does

- Asks for a stock ticker and a date range.
- Downloads historical prices from Yahoo Finance (adjusted for dividends and splits).
- Computes a short and a long moving average (e.g. MA20 and MA50).
- Generates a **buy** signal when the short average crosses above the long one and a **sell** signal when it crosses below.
- **Backtests** the strategy:
  - trades are executed at the price of the day *after* the signal, to avoid look-ahead bias;
  - each trade pays a transaction cost (0.1% by default);
  - the benchmark is buy-and-hold, starting on the first day the strategy can give a signal, so both start from the same day.
- Reports total return, maximum drawdown and the full trade history.
- Plots the price, both moving averages and the signals, plus the portfolio value of the strategy and of buy-and-hold.

## Files

- `main.py` – runs the program: asks for input and coordinates the functions.
- `functions.py` – data loading, moving averages, signal detection, backtest, performance metrics and plotting.
- `tests.py` – unit test for the backtest.
- `requirements.txt` – Python packages used.
- `.gitignore` – files and folders not added to the repository.

## How to run

You need Python installed.

1. Clone or download the repository.
2. Open a terminal in the project folder.
3. Install the packages:

```bash
python -m pip install -r requirements.txt
```

4. Run the program:

```bash
python main.py
```

5. Enter the ticker, dates and moving-average periods when asked.

Run the test with `python tests.py` (or `pytest tests.py`).

## Results

The program was tested on two market periods. Both runs used MA20 and MA50, a starting capital of $1,000 and a 0.1% transaction cost. Buy-and-hold starts on the same day the strategy can first give a signal (the first day of the long average).

| Stock | Period | Market | Strategy return | Buy-and-hold return | Strategy max drawdown | Buy-and-hold max drawdown | Trades (profitable) |
|---|---|---|---|---|---|---|---|
| AAPL | 2023-04-13 – 2026-11-09 | rising | +40.6% | +85.9% | −23.9% | −33.4% | 11 (6) |
| SPY | 2007-01-01 – 2010-12-31 | falling (2008 crisis) | +2.7% | −2.0% | −28.9% | −55.2% | 11 (5) |

### Conclusions

In a rising market (AAPL) the moving-average strategy earned roughly half as much as buy-and-hold (+40.6% vs +85.9%). Crossover signals arrive late, so the strategy is out of the market for part of the rise. Its maximum drawdown was smaller, though (−23.9% vs −33.4%).

During the crisis period (SPY 2007–2010) the strategy beat buy-and-hold: +2.7% vs −2.0%, with a maximum drawdown almost half as large (−28.9% vs −55.2%), because a sell signal took it out of the market during the 2008 crash.

Overall, in our tests the MA20/MA50 crossover did not increase returns; it mainly reduced risk, i.e. the maximum drawdown. Only about half of the trades were profitable (6/11 and 5/11), so the strategy's result comes from a few large trades rather than from most trades succeeding. With 11 trades per test, these results are illustrative, not statistically significant.

## Use of AI

We used AI (Claude) during the project for the following:

- **README formatting** – how to show commands as code blocks.
- **GitHub** – explaining GitHub error messages, which helped us understand how GitHub works in general.
- **Data format** – visualising the shape of the data downloaded from Yahoo Finance, so we could work with it more easily.
- **Data-loading function** – the code failed several times and we asked for advice; it turned out we had left out the `except` after `try`, and we added it.
- **Moving averages** – explaining the concept of moving averages in general.
- **Signal function** – finding edge cases our original code did not handle.
- **main()** – converting the data table to a list with `squeeze()` and `tolist()`.
- **Beta version** – planning the beta version, reviewing the backtest functions and finding bugs (e.g. wrong arguments and indentation), and help with formatting the docstrings and the results table. The numbers in the table come from running our program.
- **Translation** – the original version was written in Estonian; the English translation of the code and this README was made with Claude.

We wrote the logic of the functions ourselves. AI was used mainly for explanations, code review and finding bugs.

## Disclaimer

The buy and sell signals come from analysing past data. They do not guarantee future returns and are not investment advice.

## Authors

Norman Soodla, Karl Oskar Veidebaum
