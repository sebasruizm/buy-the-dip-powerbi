"""Download daily closes since January 2017 (adjusted for splits and dividends)."""
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    tickers = pd.read_csv(ROOT / "src" / "companies.csv")["ticker"]
    frames = []
    for ticker in tickers:
        history = yf.Ticker(ticker).history(start="2017-01-01", auto_adjust=True)
        if history.empty:
            raise SystemExit(f"No prices returned for {ticker}")
        frames.append(pd.DataFrame({
            "date": history.index.strftime("%Y-%m-%d"),
            "ticker": ticker,
            "close": history["Close"].to_numpy(),
        }))
        print(f"{ticker}: {len(history)} days")
    (ROOT / "data").mkdir(exist_ok=True)
    prices = pd.concat(frames).dropna()
    prices.to_csv(ROOT / "data" / "prices.csv", index=False)


if __name__ == "__main__":
    main()
