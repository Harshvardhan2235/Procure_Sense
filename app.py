"""
ProcureSense Enterprise Analytics Dashboard

Run:
    streamlit run app.py
"""

import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import text

from db import engine
from trends import (
    overall_kpis,
    spend_by_category,
    monthly_spend_trend,
    top_suppliers_by_spend,
    spend_by_department,
)


# ============================================================
# CONFIG
# ============================================================

st.set_page_config(
    page_title="ProcureSense",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# DESIGN SYSTEM
# ============================================================
# Palette:  ink #0B0E12 / panel #12161C / hairline #242B35
#           amber #E8A33D (spend, attention)
#           verdigris #3FA796 (reliability, on-time)
#           rust #C1502E (risk)
# Type:     Space Grotesk (display) / IBM Plex Sans (body) / IBM Plex Mono (data)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600;700&display=swap');

:root {
  --ink:#0B0E12;
  --panel:#12161C;
  --panel-2:#161B22;
  --hairline:#242B35;
  --text:#EDEFF2;
  --text-dim:#8A93A3;
  --amber:#E8A33D;
  --teal:#3FA796;
  --rust:#C1502E;
  --slate:#6C7A96;
}

html, body, [class*="css"] {
  font-family:'IBM Plex Sans', 'Segoe UI', Helvetica, Arial, sans-serif;
  -webkit-font-smoothing:antialiased;
  -moz-osx-font-smoothing:grayscale;
  text-rendering:optimizeLegibility;
}

.stApp {
  background-color: var(--ink);
  background-image:
    repeating-linear-gradient(0deg, rgba(255,255,255,0.018) 0px, rgba(255,255,255,0.018) 1px, transparent 1px, transparent 40px),
    repeating-linear-gradient(90deg, rgba(255,255,255,0.018) 0px, rgba(255,255,255,0.018) 1px, transparent 1px, transparent 40px),
    radial-gradient(circle at 12% 0%, rgba(232,163,61,0.07) 0%, transparent 45%);
  color: var(--text);
}

.block-container { padding-top:2.4rem; max-width:1500px; }

section[data-testid="stSidebar"] {
  background: var(--panel);
  border-right:1px solid var(--hairline);
}
section[data-testid="stSidebar"] h2 {
  font-family:'Space Grotesk', 'Segoe UI', Helvetica, sans-serif !important;
  font-size:15px !important;
  letter-spacing:.08em;
  text-transform:uppercase;
  color:var(--text) !important;
}
.stMultiSelect [data-baseweb="tag"] {
  background-color: rgba(232,163,61,0.16) !important;
  border:1px solid rgba(232,163,61,0.4) !important;
}
.stMultiSelect [data-baseweb="tag"] span { color:var(--amber) !important; }

/* HEADER */
.eyebrow {
  font-family:'IBM Plex Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
  font-size:11px;
  font-weight:600;
  letter-spacing:.22em;
  text-transform:uppercase;
  color:var(--amber);
  margin-bottom:6px;
}
h1.title {
  font-family:'Space Grotesk', 'Segoe UI', Helvetica, sans-serif;
  font-size:44px;
  font-weight:700;
  letter-spacing:-0.03em;
  color:var(--text);
  margin:0;
}
.subtitle {
  font-family:'IBM Plex Sans', 'Segoe UI', Helvetica, Arial, sans-serif;
  font-size:16px;
  color:var(--text-dim);
  margin-top:8px;
}

/* SECTION HEADERS */
.section-head { display:flex; align-items:flex-end; justify-content:space-between; margin:36px 0 16px 0; }
.section-head h2 {
  font-family:'Space Grotesk', 'Segoe UI', Helvetica, sans-serif !important;
  font-size:22px !important;
  font-weight:600 !important;
  color:var(--text) !important;
  border-bottom:1px solid var(--hairline);
  padding-bottom:12px;
  margin:2px 0 0 0 !important;
}
.section-head .eyebrow { margin-bottom:2px; }
.section-head-inner { flex:1; }

/* STAMP (signature element) */
.stamp {
  font-family:'IBM Plex Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
  border:2px dashed var(--teal);
  border-radius:50%;
  color:var(--teal);
  width:76px; height:76px;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  transform:rotate(-9deg);
  line-height:1.1;
  margin-bottom:6px;
}
.stamp .n { font-size:19px; font-weight:700; }
.stamp .s { font-size:7px; letter-spacing:.1em; font-weight:600; }

/* MANIFEST STRIP */
.manifest {
  display:flex;
  border:1px solid var(--hairline);
  border-radius:12px;
  background:var(--panel);
  overflow:hidden;
}
.manifest-item {
  flex:1;
  padding:20px 22px;
  border-right:1px solid var(--hairline);
  position:relative;
}
.manifest-item:last-child { border-right:none; }
.manifest-item::before {
  content:"";
  position:absolute; top:0; left:0; right:0; height:2px;
  background:var(--bar-color, var(--hairline));
}
.manifest-label {
  font-family:'IBM Plex Sans', 'Segoe UI', Helvetica, Arial, sans-serif;
  font-size:10.5px; font-weight:600;
  text-transform:uppercase; letter-spacing:.12em;
  color:var(--text-dim);
}
.manifest-value {
  font-family:'IBM Plex Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace;
  font-size:25px; font-weight:600;
  color:var(--text);
  margin-top:10px;
  font-variant-numeric:tabular-nums;
}

/* PANELS holding charts */
.panel-wrap { background:var(--panel-2); border:1px solid var(--hairline); border-radius:14px; padding:6px 10px 2px 10px; }

[data-testid="stDataFrame"] { border-radius:12px; border:1px solid var(--hairline); }
</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPERS
# ============================================================

def manifest(items):
    """items: list of (label, value, accent_hex_or_None)"""
    cells = []
    for label, value, accent in items:
        style = f' style="--bar-color:{accent}"' if accent else ""
        cells.append(
            f'<div class="manifest-item"{style}>'
            f'<div class="manifest-label">{label}</div>'
            f'<div class="manifest-value">{value}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="manifest">{"".join(cells)}</div>', unsafe_allow_html=True)


def section_header(eyebrow, title, stamp_value=None, stamp_label="RELIABLE"):
    stamp_html = ""
    if stamp_value is not None:
        stamp_html = (
            f'<div class="stamp"><span class="n">{stamp_value}</span>'
            f'<span class="s">{stamp_label}</span></div>'
        )
    st.markdown(
        f'<div class="section-head">'
        f'<div class="section-head-inner"><div class="eyebrow">{eyebrow}</div><h2>{title}</h2></div>'
        f'{stamp_html}'
        f'</div>',
        unsafe_allow_html=True
    )


plot_theme = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="IBM Plex Sans", color="#8A93A3", size=12),
    margin=dict(l=20, r=20, t=30, b=20),
    xaxis=dict(gridcolor="#1B212B", zeroline=False),
    yaxis=dict(gridcolor="#1B212B", zeroline=False),
)


# ============================================================
# HEADER
# ============================================================

st.markdown("""
<div class="eyebrow">ENTERPRISE PROCUREMENT INTELLIGENCE</div>
<h1 class="title">ProcureSense</h1>
<p class="subtitle">Spend visibility, supplier scoring, and reliability signals in one control tower.</p>
""", unsafe_allow_html=True)


# ============================================================
# FILTERS
# ============================================================

with engine.connect() as conn:

    categories = pd.read_sql(
        text("SELECT DISTINCT category FROM suppliers ORDER BY category"),
        conn
    )["category"].tolist()

    departments = pd.read_sql(
        text("SELECT DISTINCT department FROM purchases ORDER BY department"),
        conn
    )["department"].tolist()


with st.sidebar:

    st.markdown("## Filters")

    selected_categories = st.multiselect(
        "Supplier Category",
        categories,
        default=categories
    )

    selected_departments = st.multiselect(
        "Department",
        departments,
        default=departments
    )


# ============================================================
# KPI DATA
# ============================================================

kpis = overall_kpis()

scores_df = pd.read_sql(text("SELECT * FROM supplier_scores"), engine)


# ============================================================
# BUSINESS KPIS
# ============================================================

section_header("LEDGER", "Business Overview")

manifest([
    ("Total Spend", f"${kpis['total_spend']:,.0f}", "#E8A33D"),
    ("Orders", f"{kpis['total_orders']:,}", None),
    ("Suppliers", f"{kpis['total_suppliers']:,}", None),
    ("Average Order", f"${kpis['avg_order_value']:,.0f}", None),
    ("On Time", f"{kpis['on_time_pct']}%", "#3FA796"),
])


# ============================================================
# AI HEALTH
# ============================================================

if not scores_df.empty:

    reliability = scores_df["predicted_label"].mean() * 100
    risk_flags = int((scores_df.reliability_prob < .4).sum())

    section_header(
        "SUPPLIER SCORING", "AI Supplier Health",
        stamp_value=f"{reliability:.0f}%"
    )

    manifest([
        ("Scored", f"{len(scores_df)}", None),
        ("Reliable", f"{reliability:.0f}%", "#3FA796"),
        ("Avg Score", f"{scores_df.reliability_prob.mean():.2f}", None),
        ("Risk Flags", f"{risk_flags}", "#C1502E" if risk_flags else None),
        ("Model", scores_df.model_version.iloc[0], None),
    ])


# ============================================================
# CHARTS
# ============================================================

left, right = st.columns(2)

with left:
    section_header("TREND", "Monthly Spend")
    df = monthly_spend_trend()
    fig = px.line(df, x="month", y="total_spend", markers=True)
    fig.update_layout(**plot_theme)
    fig.update_traces(
        line_width=3,
        line_color="#E8A33D",
        marker=dict(size=7, color="#0B0E12", line=dict(width=2, color="#E8A33D")),
        hovertemplate="%{x}<br>$%{y:,.0f}<extra></extra>"
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with right:
    section_header("BREAKDOWN", "Spend By Category")
    df = spend_by_category()
    if selected_categories:
        df = df[df.category.isin(selected_categories)]
    fig = px.bar(df, x="category", y="total_spend")
    fig.update_traces(marker_color="#3FA796", marker_line_width=0)
    fig.update_layout(**plot_theme)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


left, right = st.columns(2)

with left:
    section_header("BREAKDOWN", "Department Spend")
    df = spend_by_department()
    if selected_departments:
        df = df[df.department.isin(selected_departments)]
    fig = px.bar(df, x="department", y="total_spend")
    fig.update_traces(marker_color="#E8A33D", marker_line_width=0)
    fig.update_layout(**plot_theme)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

with right:
    section_header("RANKINGS", "Top Suppliers")
    suppliers = top_suppliers_by_spend(limit=10)
    st.dataframe(suppliers, hide_index=True, use_container_width=True)


# ============================================================
# RELIABILITY TABLE
# ============================================================

section_header("SCORECARD", "Supplier Reliability Rankings")

if not scores_df.empty:

    with engine.connect() as conn:
        names = pd.read_sql(
            text("SELECT supplier_id,name,category FROM suppliers"),
            conn
        )

    final = scores_df.merge(names, on="supplier_id")
    final = final.sort_values("reliability_prob", ascending=False)

    final["flag"] = final.reliability_prob.apply(
        lambda x: "Low" if x < 0.4 else ("Medium" if x < 0.7 else "High")
    )

    st.dataframe(
        final[[
            "name", "category", "on_time_rate", "price_variance",
            "order_count", "reliability_prob", "flag"
        ]],
        hide_index=True,
        use_container_width=True,
        column_config={
            "reliability_prob": st.column_config.ProgressColumn(
                "Reliability", min_value=0, max_value=1, format="%.2f"
            ),
            "on_time_rate": st.column_config.NumberColumn(format="%.1f%%"),
        }
    )