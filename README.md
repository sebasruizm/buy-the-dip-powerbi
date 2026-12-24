# Buy the Dip: does it actually work?

**Work in progress.** A Power BI project that compares two ways of investing the same money from January 2017 to December 2026:

- **Monthly:** invest $500 on the first trading day of every month.
- **Buy the dip:** save the same $500 a month in cash, and invest it only after a stock falls 10% or 20% from its high.

## The answer so far

Waiting for a dip ended behind. Across 30 stocks, with $60,000 deposited in each:

| Strategy | Final value | Compared with monthly |
|---|---|---|
| Invest monthly | $4.93M | |
| Wait for 10% dips | $4.84M | 1.8% less |
| Wait for 20% dips | $4.57M | 7.3% less |

Waiting for 10% dips came out ahead in only 9 of the 30 stocks. Prices through December 22, 2026.

## How it works

| Step | Tool | File |
|---|---|---|
| Download daily prices | Python, yfinance | `src/get_prices.py` |
| Build the tables | SQL (DuckDB) | `sql/` |
| Check the results | pytest | `tests/` |
| Data model and report (in testing) | Power BI, DAX | `powerbi/BuyTheDip.pbip` |

## Run it

```
pip install -r requirements.txt
python src/get_prices.py
python src/build_model.py
python -m pytest
```

To open the report, open `powerbi/BuyTheDip.pbip` in Power BI Desktop, set the `DataFolder` parameter to your `data\model` folder, and refresh.

Price data comes from Yahoo Finance and isn't stored in this repository.

## Built with AI

I directed this project and used Claude to write the code, SQL and documentation.
The tests compare the SQL results with a separate day-by-day simulation.

## Limits

- The companies were picked because they are well known today, which makes every strategy look better than it would have at the time.
- Cash waiting for a dip earns no interest. Taxes and trading fees are not included.
- This is a data project, not investment advice.
