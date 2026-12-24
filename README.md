# Buy the Dip: does it actually work?

**Work in progress.** A Power BI project that compares two ways of investing the same money over 10 years:

- **Monthly:** invest $500 on the first trading day of every month.
- **Buy the dip:** save the same $500 a month in cash, and invest it only after a stock falls 10% or 20% from its high.

## How it works

| Step | Tool | File |
|---|---|---|
| Download daily prices | Python, yfinance | `src/get_prices.py` |
| Build the tables | SQL (DuckDB) | `sql/` |
| Check the results | pytest | `tests/` |
| Report | Power BI, DAX | coming next |

## Run it

```
pip install -r requirements.txt
python src/get_prices.py
python src/build_model.py
python -m pytest
```

Price data comes from Yahoo Finance and isn't stored in this repository.

## Built with AI

I directed this project and used Claude to write the code, SQL and documentation.
The tests compare the SQL results with a separate day-by-day simulation.

## Limits

- The companies were picked because they are well known today, which makes every strategy look better than it would have at the time.
- Cash waiting for a dip earns no interest. Taxes and trading fees are not included.
- This is a data project, not investment advice.
