import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from utils.ui import app_header
from utils import data_io
from utils.i18n import t, language_selector

st.set_page_config(page_title="Pitch Movement • DSL Pitching", page_icon="⚾", layout="wide")
app_header()
language_selector()
st.subheader("Pitch Movement & Characteristics")

data_store = st.session_state.get("data_store", {})
pitches = data_store.get("pitches.csv", pd.DataFrame())
roster = data_store.get("roster.csv", pd.DataFrame())

schemas = data_io.expected_schemas()
pitches = data_io.ensure_minimal_columns(pitches, schemas["pitches.csv"])
roster  = data_io.ensure_minimal_columns(roster,  schemas["roster.csv"])

if pitches.empty:
    st.warning(t("common.no_pitches"))
    st.info("👈 Go to the Home page and load your CSV files first.")
    st.stop()

# Filter to DSL players only (exclude MLB reference data)
if 'DataSource' in pitches.columns:
    pitches = pitches[pitches['DataSource'] == 'DSL'].copy()

# Check if movement data columns exist and have data
movement_cols = ["InducedVertBreak", "HorzBreak"]
missing_cols = [col for col in movement_cols if col not in pitches.columns]
if missing_cols:
    st.error(f"Movement data columns missing: {missing_cols}")
    st.info("Your pitches.csv file may need to be regenerated with the updated transformer script.")
    st.stop()

# Show data load status
st.sidebar.success(f"✓ Loaded {len(pitches):,} pitches")

# Check how many have movement data
pitches_with_movement = pitches.dropna(subset=movement_cols)
if len(pitches_with_movement) == 0:
    st.error("No pitches have movement data (InducedVertBreak and HorzBreak are all empty).")
    st.info("Run the transformer script to regenerate pitches.csv with movement data.")
    st.stop()
    
st.sidebar.info(f"📊 {len(pitches_with_movement):,} pitches with movement data")

# ---------- FILTERS ----------
with st.sidebar:
    st.header("Filters")
    
    # Player selection
    players = sorted([(pid, name) for pid, name in zip(pitches["PitcherID"].unique(), pitches["PitcherName"].unique())], 
                     key=lambda x: str(x[1]))
    player_names = [name for pid, name in players]
    sel_player_name = st.selectbox("Select Player", ["All Players"] + player_names)
    
    # Pitch type
    pitch_types = sorted([p for p in pitches["TaggedPitchType"].dropna().unique()])
    # Only set default if there are pitch types
    default_types = pitch_types if pitch_types else []
    sel_types = st.multiselect("Pitch Type", pitch_types, default=default_types)
    
    if not sel_types and pitch_types:
        st.warning("⚠️ No pitch types selected. Select at least one to see data.")
    
    # Debug info
    st.caption(f"Available types: {len(pitch_types)} | Selected: {len(sel_types)}")
    
    # Date range
    date_min = pd.to_datetime(pitches["Date"], errors="coerce").min()
    date_max = pd.to_datetime(pitches["Date"], errors="coerce").max()
    
    # Handle NaT values for date range
    if pd.isna(date_min):
        date_min = pd.Timestamp.now().date()
    else:
        date_min = date_min.date() if hasattr(date_min, 'date') else date_min
    
    if pd.isna(date_max):
        date_max = pd.Timestamp.now().date()
    else:
        date_max = date_max.date() if hasattr(date_max, 'date') else date_max
    
    date_range = st.date_input("Date range", value=(date_min, date_max))
    
    # Handle date_input returning different types
    if isinstance(date_range, tuple) and len(date_range) == 2:
        d1, d2 = date_range
    elif isinstance(date_range, tuple) and len(date_range) == 1:
        d1 = d2 = date_range[0]
    else:
        d1 = d2 = date_range
    
    st.markdown("---")
    st.caption("Movement charts show pitch characteristics from the catcher's view")

# ---------- APPLY FILTERS ----------
df = pitches.copy()
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Debug: show initial count
initial_count = len(df)

if sel_player_name != "All Players":
    df = df[df["PitcherName"] == sel_player_name]
    
after_player = len(df)

if sel_types:
    df = df[df["TaggedPitchType"].isin(sel_types)]
    
after_types = len(df)

if d1 and d2:
    df = df[(df["Date"]>=pd.to_datetime(d1)) & (df["Date"]<=pd.to_datetime(d2))]
    
after_dates = len(df)

# Clean numeric columns
numeric_cols = ["InducedVertBreak", "HorzBreak", "ReleaseVelo", "SpinRate", "Extension",
                "VertApprAngle", "HorzApprAngle", "RelHeight", "RelSide"]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

# Create plotting dataframe - only require the essential movement fields
df_plot = df.dropna(subset=["InducedVertBreak", "HorzBreak"])

after_dropna = len(df_plot)

if df_plot.empty:
    st.warning(f"No pitch movement data available for the selected filters.")
    with st.expander("🔍 Debug Information"):
        st.write(f"- Started with: {initial_count} pitches")
        st.write(f"- After player filter: {after_player} pitches")
        st.write(f"- After pitch type filter: {after_types} pitches")
        st.write(f"- After date filter: {after_dates} pitches")
        st.write(f"- After removing nulls: {after_dropna} pitches")
        st.write(f"- Selected player: {sel_player_name}")
        st.write(f"- Selected types: {sel_types}")
        st.write(f"- Date range: {d1} to {d2}")
    st.info("Try adjusting your filters or check that the pitches.csv file contains InducedVertBreak and HorzBreak data.")
    st.stop()

# ---------- SUMMARY STATS ----------
st.markdown("### Summary Statistics")
cols = st.columns(5)

with cols[0]:
    avg_velo = df["ReleaseVelo"].mean()
    st.metric("Avg Velocity", f"{avg_velo:.1f} mph" if pd.notna(avg_velo) else "—")

with cols[1]:
    avg_ivb = df["InducedVertBreak"].mean()
    st.metric("Avg IVB", f"{avg_ivb:.1f} in" if pd.notna(avg_ivb) else "—")

with cols[2]:
    avg_hb = df["HorzBreak"].mean()
    st.metric("Avg HorzBreak", f"{avg_hb:.1f} in" if pd.notna(avg_hb) else "—")

with cols[3]:
    avg_spin = df["SpinRate"].mean()
    st.metric("Avg Spin", f"{avg_spin:.0f} rpm" if pd.notna(avg_spin) else "—")

with cols[4]:
    avg_ext = df["Extension"].mean()
    st.metric("Avg Extension", f"{avg_ext:.1f} ft" if pd.notna(avg_ext) else "—")

st.markdown("---")

# ---------- PITCH MOVEMENT PLOT ----------
st.markdown("### Pitch Movement Profile")
st.caption("Induced Vertical Break vs Horizontal Break (catcher's view)")

# Color by pitch type
pitch_type_colors = {
    "Fastball": "#CE1141",
    "ChangeUp": "#2B6CB0",
    "Curveball": "#48BB78", 
    "Slider": "#ED8936",
    "Sinker": "#9F7AEA",
    "Cutter": "#F6AD55",
}

fig_movement = px.scatter(
    df_plot,
    x="HorzBreak",
    y="InducedVertBreak",
    color="TaggedPitchType",
    hover_data=["ReleaseVelo", "SpinRate", "PitcherName"],
    color_discrete_map=pitch_type_colors,
    title="",
)

fig_movement.update_layout(
    height=500,
    plot_bgcolor="rgba(18,26,42,0.5)",
    paper_bgcolor="rgba(0,0,0,0)",
    xaxis_title="Horizontal Break (inches)",
    yaxis_title="Induced Vertical Break (inches)",
    legend_title="Pitch Type",
    hovermode="closest",
)

# Add strike zone reference lines
fig_movement.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.3)
fig_movement.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.3)

fig_movement.update_traces(marker=dict(size=10, line=dict(width=1, color='white')), opacity=0.7)

st.plotly_chart(fig_movement, use_container_width=True)

# ---------- RELEASE POINT PLOT ----------
df_release = df.dropna(subset=["RelSide", "RelHeight"])
if not df_release.empty:
    st.markdown("### Release Point")
    st.caption("Release position from catcher's view (feet)")
    
    fig_release = px.scatter(
        df_release,
        x="RelSide",
        y="RelHeight",
        color="TaggedPitchType",
        hover_data=["ReleaseVelo", "Extension", "PitcherName"],
        color_discrete_map=pitch_type_colors,
    )
    
    fig_release.update_layout(
        height=400,
        plot_bgcolor="rgba(18,26,42,0.5)",
        paper_bgcolor="rgba(0,0,0,0)",
        xaxis_title="Release Side (feet)",
        yaxis_title="Release Height (feet)",
        legend_title="Pitch Type",
    )
    
    fig_release.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.3)
    fig_release.add_vline(x=0, line_dash="dash", line_color="gray", opacity=0.3)
    fig_release.update_traces(marker=dict(size=10, line=dict(width=1, color='white')), opacity=0.7)
    
    st.plotly_chart(fig_release, use_container_width=True)

# ---------- APPROACH ANGLES ----------
df_angles = df.dropna(subset=["VertApprAngle", "HorzApprAngle"])
if not df_angles.empty:
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Vertical Approach Angle")
        fig_vaa = px.box(
            df_angles,
            x="TaggedPitchType",
            y="VertApprAngle",
            color="TaggedPitchType",
            color_discrete_map=pitch_type_colors,
        )
        fig_vaa.update_layout(
            height=350,
            plot_bgcolor="rgba(18,26,42,0.5)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="",
            yaxis_title="VAA (degrees)",
            showlegend=False,
        )
        st.plotly_chart(fig_vaa, use_container_width=True)
    
    with col2:
        st.markdown("### Horizontal Approach Angle")
        fig_haa = px.box(
            df_angles,
            x="TaggedPitchType",
            y="HorzApprAngle",
            color="TaggedPitchType",
            color_discrete_map=pitch_type_colors,
        )
        fig_haa.update_layout(
            height=350,
            plot_bgcolor="rgba(18,26,42,0.5)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title="",
            yaxis_title="HAA (degrees)",
            showlegend=False,
        )
        st.plotly_chart(fig_haa, use_container_width=True)

# ---------- PITCH CHARACTERISTICS TABLE ----------
st.markdown("### Pitch Characteristics by Type")

summary = df.groupby("TaggedPitchType").agg(
    Count=("TaggedPitchType", "size"),
    AvgVelo=("ReleaseVelo", "mean"),
    AvgIVB=("InducedVertBreak", "mean"),
    AvgHB=("HorzBreak", "mean"),
    AvgSpin=("SpinRate", "mean"),
    AvgExt=("Extension", "mean"),
    AvgVAA=("VertApprAngle", "mean"),
    AvgHAA=("HorzApprAngle", "mean"),
).reset_index()

# Format the dataframe for display
summary_display = summary.copy()
summary_display["AvgVelo"] = summary_display["AvgVelo"].apply(lambda x: f"{x:.1f}" if pd.notna(x) else "—")
summary_display["AvgIVB"] = summary_display["AvgIVB"].apply(lambda x: f"{x:.1f}" if pd.notna(x) else "—")
summary_display["AvgHB"] = summary_display["AvgHB"].apply(lambda x: f"{x:.1f}" if pd.notna(x) else "—")
summary_display["AvgSpin"] = summary_display["AvgSpin"].apply(lambda x: f"{x:.0f}" if pd.notna(x) else "—")
summary_display["AvgExt"] = summary_display["AvgExt"].apply(lambda x: f"{x:.1f}" if pd.notna(x) else "—")
summary_display["AvgVAA"] = summary_display["AvgVAA"].apply(lambda x: f"{x:.1f}" if pd.notna(x) else "—")
summary_display["AvgHAA"] = summary_display["AvgHAA"].apply(lambda x: f"{x:.1f}" if pd.notna(x) else "—")

summary_display.columns = ["Pitch Type", "Count", "Velo (mph)", "IVB (in)", "HB (in)", "Spin (rpm)", "Ext (ft)", "VAA (°)", "HAA (°)"]

st.dataframe(summary_display, use_container_width=True, hide_index=True)
