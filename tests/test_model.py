"""Check the SQL against a plain day-by-day simulation on made-up prices."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from build_model import build

DATES = pd.bdate_range("2018-01-02", "2022-12-30")
RULES = {"Monthly": None, "Buy 10% dips": -0.10, "Buy 20% dips": -0.20}


@pytest.fixture(scope="module")
def data():
    rng = np.random.default_rng(7)
    prices = pd.concat([
        pd.DataFrame({"date": DATES.strftime("%Y-%m-%d"), "ticker": t,
                      "close": 100 * np.exp(np.cumsum(rng.normal(drift, vol, len(DATES))))})
        for t, drift, vol in [("UP", .0010, .01), ("FLAT", 0, .02), ("DOWN", -.0008, .02)]])
    companies = pd.DataFrame({"ticker": ["UP", "FLAT", "DOWN"], "company": "x", "sector": "x"})
    return prices, build(prices, companies)


def simulate(close, trigger):
    cash = shares = deposited = peak = 0.0
    month = prior = None
    for day, price in zip(DATES, close):
        first = day.month != month
        month = day.month
        if first:
            cash += 500
            deposited += 500
        if (first if trigger is None else prior is not None and prior <= trigger):
            shares += cash / price
            cash = 0
        peak = max(peak, price)
        prior = price / peak - 1
    return deposited, cash, shares * price + cash


@pytest.mark.parametrize("ticker", ["UP", "FLAT", "DOWN"])
@pytest.mark.parametrize("strategy", RULES)
def test_strategy_matches_simulation(data, ticker, strategy):
    prices, con = data
    got = con.execute("""SELECT deposited, cash, value FROM fact_strategy
                         WHERE ticker = ? AND strategy = ? ORDER BY date DESC LIMIT 1""",
                      [ticker, strategy]).fetchall()[0]
    close = prices.loc[prices.ticker == ticker, "close"]
    assert got == pytest.approx(simulate(close, RULES[strategy]))


def test_dips_are_consistent(data):
    _, con = data
    dips = con.sql("SELECT * FROM fact_dip").df()
    assert len(dips) and (dips.depth <= -0.10).all()
    assert (dips.dip_start <= dips.low_date).all()
    done = dips.dropna(subset=["recovered_date"])
    assert (done.recovered_date > done.low_date).all()


def test_day_with_a_missing_price_is_skipped(data):
    prices, _ = data
    last = prices.date.max()
    con = build(prices[~((prices.ticker == "UP") & (prices.date == last))],
                pd.DataFrame({"ticker": ["UP", "FLAT", "DOWN"], "company": "x", "sector": "x"}))
    ends = con.sql("SELECT ticker, max(date) AS d FROM fact_price GROUP BY ticker").df()
    assert ends.d.nunique() == 1 and str(ends.d[0].date()) < last
