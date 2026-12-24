"""Run the SQL in order and export the tables that Power BI loads."""
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TABLES = ["dim_company", "dim_date", "dim_strategy", "fact_price", "fact_dip", "fact_strategy"]


def build(prices: pd.DataFrame, companies: pd.DataFrame) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    con.register("raw_prices", prices)
    con.register("raw_companies", companies)
    for script in sorted((ROOT / "sql").glob("*.sql")):
        con.execute(script.read_text(encoding="utf-8"))
    return con


if __name__ == "__main__":
    con = build(pd.read_csv(ROOT / "data" / "prices.csv"),
                pd.read_csv(ROOT / "src" / "companies.csv", keep_default_na=False))
    out = ROOT / "data" / "model"
    out.mkdir(parents=True, exist_ok=True)
    for table in TABLES:
        con.sql(f"SELECT * FROM {table} ORDER BY ALL").write_csv(str(out / f"{table}.csv"))
        print(table, con.sql(f"SELECT count(*) FROM {table}").fetchall()[0][0], "rows")
