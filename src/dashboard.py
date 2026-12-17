"""Build one interactive page (docs/index.html) from the summary CSVs.

Run after analysis.py:  python src/dashboard.py
The page loads Plotly from a CDN, so it needs internet when opened.
"""
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from shapely.geometry import mapping, shape

ROOT = Path(__file__).resolve().parent.parent
OUT, RAW = ROOT / "outputs", ROOT / "data" / "raw"
SLATE, GREY, RED = "#2C3E50", "#B0B8C1", "#C0392B"
CFG = {"displayModeBar": False}


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(OUT / f"by_{name}.csv")


def simple_geojson() -> dict:
    """Province outlines, thinned so the page stays small."""
    g = json.loads((RAW / "canada_provinces_raw.geojson").read_text(encoding="utf-8"))
    feats = []
    for f in g["features"]:
        geom = shape(f["geometry"]).simplify(0.08, preserve_topology=True)
        feats.append({"type": "Feature", "properties": {"name": f["properties"]["name"]}, "geometry": mapping(geom)})
    return {"type": "FeatureCollection", "features": feats}


def bars(df, title, horizontal=False, label_col="category"):
    cents = df["cents_per_dollar"].tolist()
    labels = [str(x) for x in df[label_col]]
    colors = [RED if c == max(cents) else (SLATE if horizontal else GREY) for c in cents]
    hover = [f"{lab}<br>{c} cents of claims per $1 lent<br>{int(n):,} loans" for lab, c, n in zip(labels, cents, df["loans_n"])]
    if horizontal:
        fig = go.Figure(go.Bar(y=labels[::-1], x=cents[::-1], orientation="h", marker_color=colors[::-1],
                               text=[f"{c}" for c in cents[::-1]], textposition="outside",
                               hovertext=hover[::-1], hoverinfo="text", cliponaxis=False))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(showgrid=False, linecolor="#ccc")
    else:
        fig = go.Figure(go.Bar(x=labels, y=cents, marker_color=colors, text=[f"{c}" for c in cents],
                               textposition="outside", hovertext=hover, hoverinfo="text", cliponaxis=False))
        fig.update_yaxes(visible=False)
        fig.update_xaxes(showgrid=False, linecolor="#ccc")
    fig.update_layout(title=dict(text=title, x=0, font=dict(size=15)), plot_bgcolor="white", paper_bgcolor="white",
                      margin=dict(l=10, r=30, t=50, b=30), height=330, showlegend=False,
                      font=dict(family="Arial, sans-serif", size=12, color="#222"))
    return fig


checks = json.loads((OUT / "checks.json").read_text())
age = load("age").sort_values("cents_per_dollar", ascending=False).reset_index(drop=True)  # youngest businesses first
size = load("size").sort_values("category", key=lambda s: s.str.extract(r"(\d[\d,]*)")[0].str.replace(",", "").astype(float))
industry = load("industry").head(8)
prov = load("province")
year = pd.read_csv(OUT / "by_year.csv")

lent = checks["loans_total_millions_by_table"]["province"] / 1000
paid = checks["claims_total_millions_by_table"]["province"] / 1000
overall = checks["overall_cents_per_dollar"]
young = float(age.loc[age.category == "Less than 1 year", "cents_per_dollar"].iloc[0])
old = float(age.loc[age.category == "More than 3 years", "cents_per_dollar"].iloc[0])
ratio = round(young / old, 1)

f_age = bars(age, "Newer businesses cost more in claims")
f_size = bars(size, "Smaller loans cost more per dollar")
f_ind = bars(industry, "Highest claim rates by sector", horizontal=True)

names = prov["category"].replace({"Quebec": "Québec"})
f_map = go.Figure(go.Choropleth(
    geojson=simple_geojson(), locations=names, featureidkey="properties.name", z=prov["cents_per_dollar"],
    colorscale=[[0, "#F4F6F7"], [1, RED]], marker_line_color="white", marker_line_width=0.8,
    colorbar=dict(title="Cents per $1", thickness=12, len=0.7),
    customdata=prov[["loans_n"]].to_numpy(),
    hovertemplate="%{location}<br>%{z} cents of claims per $1 lent<br>%{customdata[0]:,} loans<extra></extra>",
))
f_map.update_geos(fitbounds="locations", visible=False, bgcolor="white", projection_type="mercator")
f_map.update_layout(title=dict(text="Where claims are highest (hover a province)", x=0, font=dict(size=15)),
                    margin=dict(l=0, r=0, t=50, b=0), height=330, paper_bgcolor="white",
                    font=dict(family="Arial, sans-serif", size=12, color="#222"))

f_year = go.Figure(go.Bar(x=year["fy"], y=year["claims_m"], marker_color=GREY,
                          hovertemplate="%{x}<br>$%{y:,.1f}M of claims paid<extra></extra>"))
f_year.update_layout(title=dict(text="Claims paid each year, in millions of dollars", x=0, font=dict(size=15)),
                     plot_bgcolor="white", paper_bgcolor="white", margin=dict(l=40, r=20, t=50, b=40), height=300,
                     font=dict(family="Arial, sans-serif", size=12, color="#222"))
f_year.update_xaxes(showgrid=False, tickangle=-45)
f_year.update_yaxes(gridcolor="#eee")

figs = [f_age, f_size, f_ind, f_map]
parts = [figs[0].to_html(full_html=False, include_plotlyjs="cdn", config=CFG)] + [
    f.to_html(full_html=False, include_plotlyjs=False, config=CFG) for f in figs[1:]]
year_html = f_year.to_html(full_html=False, include_plotlyjs=False, config=CFG)

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Which Canadian small business loans cost the most in claims?</title>
<style>
 body {{ font-family: Arial, sans-serif; color:#222; max-width:1100px; margin:24px auto; padding:0 16px; }}
 h1 {{ font-size:24px; line-height:1.3; margin:0 0 6px; }}
 .sub {{ color:#555; margin:0 0 18px; }}
 .kpis {{ display:flex; gap:12px; margin-bottom:12px; flex-wrap:wrap; }}
 .kpi {{ flex:1; min-width:150px; background:#F4F6F7; border-radius:6px; padding:12px 14px; }}
 .kpi b {{ display:block; font-size:26px; color:{SLATE}; }}
 .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:8px 16px; }}
 @media (max-width:800px) {{ .grid {{ grid-template-columns:1fr; }} }}
 .note {{ color:#555; font-size:13px; margin-top:14px; line-height:1.5; }}
</style></head><body>
<h1>Government claims on loans to businesses under a year old ran about {ratio} times higher per dollar than on loans to businesses over 3 years old</h1>
<p class="sub">Canada Small Business Financing Program loans made from 1999 to 2026. A claim is what the government pays a lender when a loan goes bad.</p>
<div class="kpis">
 <div class="kpi"><b>${lent:,.1f}B</b>lent</div>
 <div class="kpi"><b>${paid:,.1f}B</b>claims paid</div>
 <div class="kpi"><b>{overall} cents</b>claims per $1 lent</div>
 <div class="kpi"><b>{checks['loans_made']:,}</b>loans made</div>
</div>
<div class="grid">{''.join('<div>' + p + '</div>' for p in parts)}</div>
{year_html}
<p class="note">Numbers are cents of claims paid per dollar of loans made, all years together. Claims come years after a loan is made, so recent loans have had less time to default and their share is understated. Claims are what the government paid lenders, not the final loss after any money recovered. The source tables are totals, not single loans, so this shows where claims cluster and does not predict which new loan will fail. Nunavut (11 loans) and Yukon (112 loans) are too small to read much into. The last year may be incomplete.
Source: Canada Small Business Financing Program statistics, Innovation, Science and Economic Development Canada, via open.canada.ca. Province outlines from Natural Earth. Code and method: <a href="https://github.com/Iliya-Valizadeh/csbfp-loan-losses">github.com/Iliya-Valizadeh/csbfp-loan-losses</a>.</p>
</body></html>"""

(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "index.html").write_text(page, encoding="utf-8")
print(f"wrote docs/index.html ratio={ratio} young={young} old={old} size_kb={len(page)//1024}")
