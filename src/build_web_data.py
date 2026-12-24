"""Summarize the model by month for the web page (docs/data.js). Prices are indexed, not published."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "data" / "model"
STRATEGIES = ["Monthly", "Buy 10% dips", "Buy 20% dips"]


def main() -> None:
    companies = pd.read_csv(MODEL / "dim_company.csv", keep_default_na=False)
    results = pd.read_csv(MODEL / "fact_strategy.csv")
    prices = pd.read_csv(MODEL / "fact_price.csv")
    results["month"], prices["month"] = results["date"].str[:7], prices["date"].str[:7]
    values = results.pivot_table(index="month", columns=["ticker", "strategy"], values="value")
    monthly = prices.groupby(["ticker", "month"]).agg(close=("close", "last"), drop=("drawdown", "min"))

    def entry(name, sector, tickers):
        total = [values[[(t, s) for t in tickers]].sum(axis=1).round(1).tolist() for s in STRATEGIES]
        out = {"name": name, "sector": sector, "stocks": len(tickers), "values": total}
        if len(tickers) == 1:
            one = monthly.loc[tickers[0]]
            out["price"] = (100 * one["close"] / one["close"].iloc[0]).round(1).tolist()
            out["drop"] = one["drop"].round(2).tolist()
        return out

    stocks = companies[companies["kind"] == "Stock"].sort_values("company", key=lambda c: c.str.lower())
    data = {
        "months": values.index.tolist(),
        "through": results["date"].max(),
        "all": entry("All 30 stocks", "", stocks["ticker"].tolist()),
        "stocks": [entry(r.company, r.sector, [r.ticker]) for r in stocks.itertuples()],
    }
    text = json.dumps(data, separators=(",", ":"))
    (ROOT / "docs" / "data.js").write_text(f"window.DATA={text};\n", encoding="utf-8")


if __name__ == "__main__":
    main()
