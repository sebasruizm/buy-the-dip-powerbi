# Does buying the dip actually work?

A Power BI dashboard, built with AI, that tests a popular piece of investing advice on 30 stocks and 10 years of prices.

**[Try the interactive web version](https://sebasruizm.github.io/buy-the-dip-powerbi/)** (no Power BI needed)

![The verdict page: waiting for the dip lost](images/verdict.jpg)

## The answer: no, not usually

Three investors each put aside $500 a month per stock from January 2017 to December 22, 2026. One invests right away. The other two hold cash until the stock closes 10% or 20% below its high.

| Strategy | Final value | Compared with monthly |
|---|---|---|
| Invest every month | $4.93M | |
| Wait for 10% dips | $4.84M | 1.8% less |
| Wait for 20% dips | $4.57M | 7.3% less |

Waiting for 10% dips won in only 9 of the 30 stocks. Cash that sits out usually misses more growth than the discount is worth.

## The dashboard

**Every dip since 2017.** 279 falls of 10% or more. 91% have recovered, but some stocks have been down for years.

![Timeline of every dip by stock](images/every-dip.jpg)

**Pick a stock.** The text, charts and winner update for any company.

![Boeing page](images/pick-a-stock.jpg)

## What's inside

| Part | Tools | Where |
|---|---|---|
| Get the prices | Python, yfinance | `src/get_prices.py` |
| Find the dips and run the strategies | SQL window functions, DuckDB | `sql/` |
| Data model | Star schema, DAX, saved as text (TMDL) | `powerbi/BuyTheDip.SemanticModel` |
| Animated cards | HTML, CSS and SVG written in DAX, shown with the HTML Content visual | `Hero HTML` and similar measures |
| Mini charts in the table | SVG written in DAX, no add-on needed | `Price Sparkline` |
| Custom charts | Deneb (Vega-Lite) | `powerbi/BuyTheDip.Report` |
| Web version | HTML, CSS, SVG, JavaScript | `docs/` |
| Automatic tests | pytest, GitHub Actions | `tests/` |

The tests check the SQL against a separate day-by-day simulation. The dashboard's totals were also checked against the SQL results.

## Two bugs worth knowing about

- **A chart that came up empty.** Strategy names are sorted by a hidden column. Filtering to "Monthly" left that hidden column's filter in place, so the comparison returned blank. `REMOVEFILTERS(Strategy)` fixed it.
- **Deposits that were three times too high.** Every strategy has its own deposit rows, so adding them up counted the same $60,000 three times.

## Open it yourself

You need Python and Power BI Desktop (Windows).

```
pip install -r requirements.txt
python src/get_prices.py
python src/build_model.py
```

Then open `powerbi/BuyTheDip.pbip`, set the `DataFolder` parameter to your `data\model` folder, and refresh. Daily prices come from Yahoo Finance and aren't stored here.

## How AI was used

I chose the question, the tools and the direction for the design, and reviewed the results. Claude wrote the code, SQL, DAX and documentation, and tested the report in Power BI Desktop.

## Limits

- These companies were picked because they are well known today, which makes every strategy look better than it would have in 2017.
- Waiting cash earns no interest. Taxes and trading fees are left out.
- This is a data project, not investment advice.
