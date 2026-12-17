"""Turn the messy government CSV tables into tidy rows.

Each source file lists a category (province, sector, loan size, business age),
then one row per fiscal year with loans made and claims paid, then a Subtotal row.
Values are in thousands of dollars. A dash means zero.
"""
import csv
import re
from pathlib import Path

import pandas as pd


def num(s: str) -> float:
    s = s.strip().replace(" ", "").replace(",", "")
    if s in ("-", ""):
        return 0.0
    neg = s.startswith("(") and s.endswith(")")
    v = float(s.strip("()"))
    return -v if neg else v


def parse_table(path: Path) -> pd.DataFrame:
    rows, cat = [], None
    with open(path, encoding="cp1252", errors="replace", newline="") as f:
        for raw in csv.reader(f):
            cells = [c.strip() for c in raw]
            if not any(cells):
                continue
            # find the fiscal year / Subtotal cell
            idx = next((i for i, c in enumerate(cells) if re.fullmatch(r"\d{4}\D{1,3}\d{2,4}", c) or c.lower().startswith("subtotal")), None)
            if idx is None:
                continue
            if idx > 0 and cells[0]:
                cat = cells[0]
            vals = [c for c in cells[idx + 1:] if c != ""]
            if len(vals) < 8 or cat is None:
                continue
            try:
                n_loans, v_loans, _, _, n_claims, v_claims = (num(x) for x in vals[:6])
            except ValueError:
                continue
            rows.append(dict(category=cat, fy=re.sub(r"\D+", "-", cells[idx]) if cells[idx][:1].isdigit() else cells[idx], loans_n=n_loans, loans_k=v_loans,
                             claims_n=n_claims, claims_k=v_claims))
    df = pd.DataFrame(rows)
    df["is_total"] = df["fy"].str.lower().str.startswith("subtotal")
    return df


if __name__ == "__main__":
    raw = Path(__file__).resolve().parent.parent / "data" / "raw"
    for name in ("province", "industry", "size", "age"):
        d = parse_table(raw / f"{name}.csv")
        t = d[d.is_total]
        print(name, len(d), "rows;", len(t), "subtotals")
        print(t[["category", "loans_n", "loans_k", "claims_n", "claims_k"]].to_string(index=False)[:1800])
