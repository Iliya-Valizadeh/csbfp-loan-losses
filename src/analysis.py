"""Loss rates for Canada Small Business Financing Program loans.

Reads the four government tables in data/raw, writes summary CSVs and checks.json to outputs/.
Loss rate here means claims paid per dollar of loans made, over all fiscal years 1999-2000 to 2025-26.
"""
import json
import re
from pathlib import Path

import pandas as pd

from parse import parse_table

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "outputs"

CLEAN = {
    "Newfoundland and Labrador": "Newfoundland and Labrador",
    "Quebec": "Québec",
}


def tidy(label: str) -> str:
    return re.sub(r"\s+", " ", label).strip()


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """One row per category from the Subtotal lines, with the claims rate."""
    t = df[df.is_total].copy()
    t["category"] = t["category"].map(tidy)
    # The English table ends at its Total row; a French copy follows it, so stop there.
    stop = t["category"].str.startswith("Total").to_numpy().nonzero()[0]
    if len(stop):
        t = t.iloc[: stop[0]]
    t = t.groupby("category", as_index=False)[["loans_n", "loans_k", "claims_n", "claims_k"]].sum()
    t["loans_m"] = (t["loans_k"] / 1000).round(1)
    t["claims_m"] = (t["claims_k"] / 1000).round(1)
    t["cents_per_dollar"] = (100 * t["claims_k"] / t["loans_k"]).round(1)
    return t.drop(columns=["loans_k", "claims_k"]).sort_values("cents_per_dollar", ascending=False)


def by_year(df: pd.DataFrame) -> pd.DataFrame:
    """National totals by fiscal year, from the English Total block of the province table."""
    y = df[(~df.is_total) & df["category"].map(tidy).str.startswith("Total")].copy()
    y["start"] = y["fy"].str[:4].astype(int)
    y = y.drop_duplicates("start", keep="first").sort_values("start")  # the French copy repeats each year
    y["fy"] = y["start"].map(lambda s: f"{s}-{(s + 1) % 100:02d}")
    y["loans_m"] = (y["loans_k"] / 1000).round(1)
    y["claims_m"] = (y["claims_k"] / 1000).round(1)
    y["cents_per_dollar"] = (100 * y["claims_k"] / y["loans_k"]).round(1)
    return y[["fy", "loans_m", "claims_m", "cents_per_dollar"]]


def run() -> dict:
    OUT.mkdir(exist_ok=True)
    tables = {n: parse_table(RAW / f"{n}.csv") for n in ("province", "industry", "size", "age")}
    out = {n: summarize(d) for n, d in tables.items()}
    for n, d in out.items():
        d.to_csv(OUT / f"by_{n}.csv", index=False)
    year = by_year(tables["province"])
    year.to_csv(OUT / "by_year.csv", index=False)

    totals = {n: float(o["loans_m"].sum() * 1000) for n, o in out.items()}
    claims = {n: float(o["claims_m"].sum() * 1000) for n, o in out.items()}
    checks = {
        "loans_total_millions_by_table": {n: round(v / 1000, 1) for n, v in totals.items()},
        "claims_total_millions_by_table": {n: round(v / 1000, 1) for n, v in claims.items()},
        "loans_made": int(out["province"]["loans_n"].sum()),
        "claims_paid": int(out["province"]["claims_n"].sum()),
        "overall_cents_per_dollar": round(100 * claims["province"] / totals["province"], 1),
        "years_covered": [year["fy"].iloc[0], year["fy"].iloc[-1]],
    }
    (OUT / "checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    return checks


if __name__ == "__main__":
    c = run()
    print(json.dumps(c, indent=1))
    for n in ("province", "industry", "size", "age"):
        print("\n" + n)
        print(pd.read_csv(OUT / f"by_{n}.csv")[["category", "loans_n", "loans_m", "claims_m", "cents_per_dollar"]].to_string(index=False)[:1500])
