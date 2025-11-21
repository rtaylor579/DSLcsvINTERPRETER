import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

from utils.ui import app_header
from utils import data_io
from utils.i18n import t, language_selector

st.set_page_config(page_title="Leaderboards • DSL Pitching", page_icon="📊", layout="wide")
app_header()
language_selector()
st.subheader(t("leaderboards.title"))

data_store = st.session_state.get("data_store", {})
pitches = data_store.get("pitches.csv", pd.DataFrame())
roster = data_store.get("roster.csv", pd.DataFrame())

schemas = data_io.expected_schemas()
pitches = data_io.ensure_minimal_columns(pitches, schemas["pitches.csv"])
roster  = data_io.ensure_minimal_columns(roster,  schemas["roster.csv"])

if pitches.empty:
    st.warning(t("common.no_pitches"))
    st.stop()

# Filter to DSL players only (exclude MLB reference data)
if 'DataSource' in pitches.columns:
    pitches = pitches[pitches['DataSource'] == 'DSL'].copy()

# ---------- FILTERS ----------
with st.sidebar:
    st.header(t("leaderboards.filters"))
    pitch_types = sorted([p for p in pitches["TaggedPitchType"].dropna().unique()])
    sel_types = st.multiselect(t("leaderboards.pitch_type"), pitch_types, default=pitch_types[:3] if pitch_types else [])
    counts = sorted([c for c in pitches["Count"].dropna().unique()])
    sel_counts = st.multiselect(t("leaderboards.count"), counts, default=counts)
    bhands = sorted([b for b in pitches["BatterHand"].dropna().unique()])
    sel_bhands = st.multiselect(t("leaderboards.batter_hand"), bhands, default=bhands)
    date_min = pd.to_datetime(pitches["Date"], errors="coerce").min()
    date_max = pd.to_datetime(pitches["Date"], errors="coerce").max()
    d1, d2 = st.date_input(t("leaderboards.date_range"), value=(date_min, date_max))
    st.markdown("---")
    view_mode = st.radio("View", ["Bars", "Cards"], horizontal=True)
    metric_label_map = {
        t("metric.swing"): "Swing%",
        t("metric.miss"):  "Miss%",
        t("metric.swstr"): "SwStr%",
        t("metric.zone"):  "Zone%",
        t("metric.pitches"): "Pitches",
        "Avg Velocity": "AvgVelo",
        "Avg IVB": "AvgIVB",
        "Avg HorzBreak": "AvgHB",
        "Avg SpinRate": "AvgSpinRate",
        "Avg Extension": "AvgExtension",
    }
    sel_metric_label = st.selectbox(t("leaderboards.metric"), list(metric_label_map.keys()))
    sel_metric = metric_label_map[sel_metric_label]
    sort_desc = st.toggle(t("leaderboards.sort_desc"), value=True)
    top_n = st.slider("Top N", 5, 50, 15)

# ---------- APPLY FILTERS ----------
df = pitches.copy()
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
if sel_types:   df = df[df["TaggedPitchType"].isin(sel_types)]
if sel_counts:  df = df[df["Count"].isin(sel_counts)]
if sel_bhands:  df = df[df["BatterHand"].isin(sel_bhands)]
if d1 and d2:   df = df[(df["Date"]>=pd.to_datetime(d1)) & (df["Date"]<=pd.to_datetime(d2))]

# Safety on flags
for c in ["IsSwing","IsMiss","IsInPlay","IsInZone"]:
    if c not in df.columns:
        df[c] = 0
df[["IsSwing","IsMiss","IsInPlay","IsInZone"]] = df[["IsSwing","IsMiss","IsInZone","IsInPlay"]].fillna(0).astype(float)

# ---------- AGG ----------
group_cols = ["PitcherID","PitcherName"]
agg = df.groupby(group_cols).agg(
    Pitches=("PitcherID","size"),
    Swings=("IsSwing","sum"),
    Misses=("IsMiss","sum"),
    InZone=("IsInZone","sum"),
    AvgVelo=("ReleaseVelo","mean"),
    AvgIVB=("InducedVertBreak","mean"),
    AvgHB=("HorzBreak","mean"),
    AvgSpinRate=("SpinRate","mean"),
    AvgExtension=("Extension","mean"),
).reset_index()

if agg.empty:
    st.info("No results for the current filters.")
    st.stop()

# rates as 0..1 floats
agg["Swing%"] = (agg["Swings"] / agg["Pitches"]).replace([np.inf, -np.inf], np.nan).fillna(0)
agg["Miss%"]  = (agg["Misses"] / agg["Swings"]).replace([np.inf, -np.inf], np.nan).fillna(0)
agg["SwStr%"] = (agg["Misses"] / agg["Pitches"]).replace([np.inf, -np.inf], np.nan).fillna(0)
agg["Zone%"]  = (agg["InZone"] / agg["Pitches"]).replace([np.inf, -np.inf], np.nan).fillna(0)

# Percentiles for tinting
def pct_rank(s):
    return s.rank(pct=True).fillna(0.0)

for m in ["Swing%","Miss%","SwStr%","Zone%","Pitches","AvgVelo","AvgIVB","AvgHB","AvgSpinRate","AvgExtension"]:
    if m in agg.columns:
        agg[f"{m}_pct"] = pct_rank(agg[m])

# Sort + top N
view = agg.sort_values(sel_metric, ascending=not sort_desc).head(top_n).reset_index(drop=True)
view["Rank"] = view.index + 1

# ---------- ACTIVE FILTER CHIPS ----------
chip_html = []
if sel_types:  chip_html.append(f"<span class='chip'>Types: {', '.join(sel_types)}</span>")
if sel_counts: chip_html.append(f"<span class='chip'>Count: {', '.join(sel_counts)}</span>")
if sel_bhands: chip_html.append(f"<span class='chip'>Bats: {', '.join(sel_bhands)}</span>")
if d1 and d2:  chip_html.append(f"<span class='chip'>{pd.to_datetime(d1).date()} → {pd.to_datetime(d2).date()}</span>")

st.markdown("""
<style>
.chip{display:inline-block;padding:6px 10px;margin:0 6px 6px 0;border:1px solid #243451;border-radius:999px;background:#18223a;font-size:12px}
.card{border:1px solid #243451;background:#121a2a;border-radius:16px;padding:14px;height:100%}
.badge{background:#CE1141;color:white;border-radius:999px;padding:2px 8px;font-weight:700;margin-right:8px}
.metric{font-size:28px;font-weight:800;line-height:1}
.sub{opacity:0.8;font-size:12px}
.bar{width:100%;height:8px;border-radius:6px;background:#1b2540;overflow:hidden}
.fill{height:8px;border-radius:6px;background:#2b6cb0}
.row{display:flex;gap:14px;align-items:center}
.name{font-weight:700}
</style>
""", unsafe_allow_html=True)

if chip_html:
    st.markdown(" ".join(chip_html), unsafe_allow_html=True)

# ---------- HELPERS ----------
def fmt_value(metric_name: str, val: float) -> str:
    """Format metric values: rates as %, Pitches as int, movement metrics with 1 decimal."""
    if pd.isna(val):
        return "—"
    if metric_name == "Pitches":
        return f"{int(val)}"
    if metric_name in ["AvgVelo", "AvgIVB", "AvgHB", "AvgSpinRate", "AvgExtension"]:
        return f"{val:.1f}"
    return f"{val*100:.1f}%"  # convert 0..1 to percentage text

# ---------- VIEW: BARS ----------
if view_mode == "Bars":
    plot_df = view.sort_values(sel_metric, ascending=True).copy()
    # Show text already formatted appropriately
    plot_df["display_val"] = plot_df[sel_metric].apply(lambda v: fmt_value(sel_metric, v))
    fig = px.bar(
        plot_df,
        x=sel_metric, y="PitcherName",
        orientation="h",
        text="display_val",
    )
    fig.update_layout(
        height=520, margin=dict(l=10,r=10,t=20,b=10),
        xaxis_title=sel_metric_label, yaxis_title="",
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False
    )
    # Format axis appropriately
    if sel_metric in ["Swing%", "Miss%", "SwStr%", "Zone%"]:
        fig.update_xaxes(tickformat=".0%")
    fig.update_traces(textposition="outside", cliponaxis=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption(t("leaderboards.tip"))

# ---------- VIEW: CARDS ----------
else:
    cols = st.columns(3)
    for i, row in view.iterrows():
        with cols[i % 3]:
            # progress width calculation
            if sel_metric == "Pitches":
                maxp = max(1, view["Pitches"].max())
                width = int(100 * (row["Pitches"]/maxp))
            elif sel_metric in ["Swing%", "Miss%", "SwStr%", "Zone%"]:
                width = int(100 * row[sel_metric])
            else:
                # For movement metrics, use percentile
                pct_col = f"{sel_metric}_pct"
                if pct_col in row:
                    width = int(100 * row[pct_col])
                else:
                    width = 50
            width = max(2, min(width, 100))
            display_val = fmt_value(sel_metric, row[sel_metric])
            pct_col = f"{sel_metric}_pct"
            pct = int(float(row[pct_col]) * 100) if pct_col in row else 0

            st.markdown(f"""
<div class="card">
  <div class="row">
    <span class="badge">#{int(row['Rank'])}</span>
    <div class="name">{row['PitcherName']}</div>
  </div>
  <div style="margin-top:8px" class="row">
    <div class="metric">{display_val}</div>
    <div class="sub" style="margin-left:auto">{sel_metric_label}</div>
  </div>
  <div class="bar" style="margin:8px 0 6px 0;"><div class="fill" style="width:{width}%"></div></div>
  <div class="row sub">
    <div>Pitches: {int(row['Pitches'])}</div>
    <div style="margin-left:auto">Percentile: {pct}%</div>
  </div>
</div>
""", unsafe_allow_html=True)
    st.caption(t("leaderboards.tip"))

