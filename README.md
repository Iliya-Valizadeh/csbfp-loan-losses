# Canadian small business loan claims

Which Canadian small business loans cost the government the most when they go bad?

Interactive page: https://iliya-valizadeh.github.io/csbfp-loan-losses/

Tableau Public dashboard: https://public.tableau.com/app/profile/iliya.valizadeh/viz/CanadaSmallBusinessLoanClaims/Dashboard1

The Canada Small Business Financing Program helps small businesses get loans from banks. If a loan defaults, the government pays the lender a claim. I used the program's public tables to see where claims cluster.

## What I found

Loans made from 1999 to 2026 total $30.5B across 214,158 loans. Claims paid total $1.8B. That is 6.0 cents of claims for every dollar lent.

- Businesses under a year old ran 7.4 cents per dollar. Businesses over 3 years old ran 2.7 cents. That is about 2.7 times higher.
- Loans up to $250,000 ran 7.1 cents. Loans over $500,000 ran under 1 cent.
- Information and cultural industries (9.7 cents) and manufacturing (9.4) are highest. Mining and oil and gas (1.2) is lowest.
- Ontario is highest among the big provinces at 7.7 cents. Quebec is 6.4. Saskatchewan and Alberta are 2.8 and 4.3.
- Claims peaked in the 2008 to 2010 years, then fell, and rose again in 2025 to 2026.

## What I did not do

The page shows totals by group, not single loans. It does not predict which new loan will fail. Recent loans have had less time to default, so the newest years look better than they will end up. Claims are what the government paid, not the final loss after any money recovered. Nunavut (11 loans) and Yukon (112 loans) are too small to read much into.

## How it works

1. `src/parse.py` reads the four government CSVs (province, sector, loan size, business age). They are bilingual tables with year rows and subtotal rows, so this step turns them into tidy rows.
2. `src/analysis.py` adds up claims and loans for each group and writes CSVs to `outputs/`. A test checks that the four tables agree on the grand total.
3. `src/dashboard.py` builds the page in `docs/index.html` with Plotly.

To run it:

```
pip install -r requirements.txt
python src/analysis.py
python src/dashboard.py
pytest
```

The source tables are in `data/raw/`. Data: Canada Small Business Financing Program statistics, Innovation, Science and Economic Development Canada, on open.canada.ca. Province outlines from Natural Earth.

I also built a similar page for US loans: https://github.com/Iliya-Valizadeh/sba-loan-losses
