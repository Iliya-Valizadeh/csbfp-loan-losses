import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import analysis  # noqa: E402


def test_tables_agree_on_totals():
    c = analysis.run()
    loans = c["loans_total_millions_by_table"]
    claims = c["claims_total_millions_by_table"]
    assert max(loans.values()) - min(loans.values()) < 1.0  # four tables, one total
    assert max(claims.values()) - min(claims.values()) < 0.5
    assert 5.5 < c["overall_cents_per_dollar"] < 6.5
