# What is weak

Known gaps in this repo, in plain terms.

## README numbers that CLAIMS.md cannot check by tool

- The size cut-offs $250,000 and $500,000 come from the labels in the government's loan-size table (`data/raw/size.csv`). No output file holds them as numbers, so they have no row in [CLAIMS.md](../CLAIMS.md).
- The totals $30.5B and $1.8B are rounded from 30,523.4 million and 1,826.6 million. The rows exist, but `claims_check.py` compares numbers as written and cannot convert millions to billions, so it flags both.

## Other weak points

- "Claims peaked in the 2008 to 2010 years" means the highest claims per dollar lent (11.3 and 11.5 cents in `outputs/by_year.csv`). In dollars, 2025-26 is higher (130.1 million against 109.5 million), because more was lent.
- There is no CI workflow in this repo. The tests run only on my machine.
