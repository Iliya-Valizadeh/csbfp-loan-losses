# Claims

Every number in this repo's README has a row here. Each row says where the number
comes from and which command makes that file. Values are read from the files in
`outputs/`, which `python src/analysis.py` writes from the tables in `data/raw/`.

Small whole numbers (0 to 10), years and dates are skipped. Numbers without a source are
listed in [docs/whats_weak.md](docs/whats_weak.md).

| Claim | Value | Source | Command |
|---|---|---|---|
| Loans made, 1999-00 to 2025-26, README says $30.5B | 30,523.4 million | `outputs/checks.json#loans_total_millions_by_table.province` | `python src/analysis.py` |
| Loans made, count | 214,158 | `outputs/checks.json#loans_made` | `python src/analysis.py` |
| Claims paid, README says $1.8B | 1,826.6 million | `outputs/checks.json#claims_total_millions_by_table.province` | `python src/analysis.py` |
| Claims per dollar lent, all loans, in cents | 6.0 | `outputs/checks.json#overall_cents_per_dollar` | `python src/analysis.py` |
| Cents per dollar, business under 1 year old (row "Less than 1 year", field cents_per_dollar) | 7.4 | `outputs/by_age.csv` | `python src/analysis.py` |
| Cents per dollar, business over 3 years old (row "More than 3 years", field cents_per_dollar) | 2.7 | `outputs/by_age.csv` | `python src/analysis.py` |
| Ratio of the two age groups (7.4 / 2.7 = 2.74, from) | 2.7 times | `outputs/by_age.csv` | `python src/analysis.py` |
| Cents per dollar, loans up to $250,000 (row "$0 to $250,000", field cents_per_dollar) | 7.1 | `outputs/by_size.csv` | `python src/analysis.py` |
| Cents per dollar, information and cultural industries (row "Information and cultural industries", field cents_per_dollar) | 9.7 | `outputs/by_industry.csv` | `python src/analysis.py` |
| Cents per dollar, manufacturing (row "Manufacturing", field cents_per_dollar) | 9.4 | `outputs/by_industry.csv` | `python src/analysis.py` |
| Cents per dollar, mining and oil and gas (row "Mining, and oil and gas extraction", field cents_per_dollar) | 1.2 | `outputs/by_industry.csv` | `python src/analysis.py` |
| Cents per dollar, Ontario (row "Ontario", field cents_per_dollar) | 7.7 | `outputs/by_province.csv` | `python src/analysis.py` |
| Cents per dollar, Quebec (row "Quebec", field cents_per_dollar) | 6.4 | `outputs/by_province.csv` | `python src/analysis.py` |
| Cents per dollar, Saskatchewan (row "Saskatchewan", field cents_per_dollar) | 2.8 | `outputs/by_province.csv` | `python src/analysis.py` |
| Cents per dollar, Alberta (row "Alberta", field cents_per_dollar) | 4.3 | `outputs/by_province.csv` | `python src/analysis.py` |
| Loans in Nunavut (row "Nunavut", field loans_n) | 11 | `outputs/by_province.csv` | `python src/analysis.py` |
| Loans in Yukon (row "Yukon", field loans_n) | 112 | `outputs/by_province.csv` | `python src/analysis.py` |
| Cents per dollar, 2025-26 (row "2025-26", field cents_per_dollar) | 7.3 | `outputs/by_year.csv` | `python src/analysis.py` |
| Highest yearly cents per dollar, 2008-09 and 2009-10 (rows "2008-09" and "2009-10", field cents_per_dollar) | 11.3, 11.5 | `outputs/by_year.csv` | `python src/analysis.py` |
