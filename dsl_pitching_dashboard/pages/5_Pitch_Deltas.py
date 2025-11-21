import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from utils.ui import app_header
from utils import data_io
from utils.i18n import t, language_selector

st.set_page_config(page_title="Pitch Deltas • DSL Pitching", page_icon="📈", layout="wide")
app_header()
language_selector()
st.subheader("Pitch Type Deltas (vs Fastball)")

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

# Clean numeric columns
numeric_cols = ["ReleaseVelo", "VertApprAngle", "HorzApprAngle", "InducedVertBreak", "HorzBreak", "SpinRate"]
for col in numeric_cols:
    if col in pitches.columns:
        pitches[col] = pd.to_numeric(pitches[col], errors="coerce")

# ---------- FILTERS ----------
with st.sidebar:
    st.header("Filters")
    
    # Player selection
    players = sorted([(pid, name) for pid, name in zip(pitches["PitcherID"].dropna().unique(), 
                                                         pitches["PitcherName"].dropna().unique())], 
                     key=lambda x: str(x[1]))
    
    if not players:
        st.error("No players found in data")
        st.stop()
    
    player_names = [name for pid, name in players]
    sel_player_name = st.selectbox("Select Player", player_names)
    
    # Get selected player's ID
    sel_player_id = [pid for pid, name in players if name == sel_player_name][0]
    
    st.markdown("---")
    st.caption("Deltas are calculated as: Secondary Pitch - Fastball")
    st.caption("Positive values mean the secondary pitch has MORE of that metric")

# Filter to selected player
df = pitches[pitches["PitcherID"] == sel_player_id].copy()

if df.empty:
    st.warning(f"No data found for {sel_player_name}")
    st.stop()

st.info(f"📊 Analyzing {len(df)} pitches from **{sel_player_name}**")

# ---------- CALCULATE AVERAGES BY PITCH TYPE ----------
pitch_type_stats = df.groupby("TaggedPitchType").agg({
    "ReleaseVelo": ["mean", "std", "count"],
    "VertApprAngle": ["mean", "std"],
    "HorzApprAngle": ["mean", "std"],
    "InducedVertBreak": ["mean", "std"],
    "HorzBreak": ["mean", "std"],
    "SpinRate": ["mean", "std"],
}).round(2)

# Flatten column names
pitch_type_stats.columns = ['_'.join(col).strip() for col in pitch_type_stats.columns.values]
pitch_type_stats = pitch_type_stats.reset_index()

# Identify fastball (could be "Fastball", "Sinker", or "Cutter" depending on arsenal)
fastball_types = ["Fastball", "Sinker", "Four-Seam", "TwoSeam"]
fastball = None
for fb_type in fastball_types:
    if fb_type in pitch_type_stats["TaggedPitchType"].values:
        fastball = fb_type
        break

if fastball is None:
    # Use the hardest pitch as fastball
    fastball = pitch_type_stats.loc[pitch_type_stats["ReleaseVelo_mean"].idxmax(), "TaggedPitchType"]

# Get fastball values
fb_stats = pitch_type_stats[pitch_type_stats["TaggedPitchType"] == fastball].iloc[0]
fb_velo = fb_stats["ReleaseVelo_mean"]
fb_vaa = fb_stats["VertApprAngle_mean"]
fb_haa = fb_stats["HorzApprAngle_mean"]
fb_ivb = fb_stats["InducedVertBreak_mean"]
fb_hb = fb_stats["HorzBreak_mean"]
fb_spin = fb_stats["SpinRate_mean"]

# Calculate deltas
pitch_type_stats["Velo_Delta"] = pitch_type_stats["ReleaseVelo_mean"] - fb_velo
pitch_type_stats["VAA_Delta"] = pitch_type_stats["VertApprAngle_mean"] - fb_vaa
pitch_type_stats["HAA_Delta"] = pitch_type_stats["HorzApprAngle_mean"] - fb_haa
pitch_type_stats["IVB_Delta"] = pitch_type_stats["InducedVertBreak_mean"] - fb_ivb
pitch_type_stats["HB_Delta"] = pitch_type_stats["HorzBreak_mean"] - fb_hb
pitch_type_stats["Spin_Delta"] = pitch_type_stats["SpinRate_mean"] - fb_spin

# Remove fastball from delta display (delta of 0 is not interesting)
delta_stats = pitch_type_stats[pitch_type_stats["TaggedPitchType"] != fastball].copy()

# ---------- DISPLAY FASTBALL BASELINE ----------
st.markdown(f"### 🎯 Baseline: {fastball}")
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.metric("Velocity", f"{fb_velo:.1f} mph")
with col2:
    st.metric("VAA", f"{fb_vaa:.1f}°")
with col3:
    st.metric("HAA", f"{fb_haa:.1f}°")
with col4:
    st.metric("IVB", f"{fb_ivb:.1f} in")
with col5:
    st.metric("HB", f"{fb_hb:.1f} in")
with col6:
    st.metric("Spin", f"{fb_spin:.0f} rpm")

if delta_stats.empty:
    st.info(f"{sel_player_name} only throws {fastball}. Add more pitch types to see deltas.")
    st.stop()

st.markdown("---")

# ---------- DELTA SUMMARY CARDS ----------
st.markdown(f"### 📊 Secondary Pitch Deltas (vs {fastball})")

# Create color mapping
pitch_type_colors = {
    "Fastball": "#CE1141",
    "ChangeUp": "#2B6CB0",
    "Curveball": "#48BB78", 
    "Slider": "#ED8936",
    "Sinker": "#9F7AEA",
    "Cutter": "#F6AD55",
    "Splitter": "#FC8181",
}

for idx, row in delta_stats.iterrows():
    pitch_type = row["TaggedPitchType"]
    count = int(row["ReleaseVelo_count"])
    
    with st.expander(f"**{pitch_type}** ({count} pitches)", expanded=True):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### Velocity Delta")
            delta_velo = row["Velo_Delta"]
            st.metric(
                "Δ Velocity", 
                f"{delta_velo:+.1f} mph",
                delta=f"{delta_velo:.1f} mph",
                delta_color="off"
            )
            st.caption(f"Avg: {row['ReleaseVelo_mean']:.1f} mph (σ={row['ReleaseVelo_std']:.1f})")
        
        with col2:
            st.markdown("#### VAA Delta")
            delta_vaa = row["VAA_Delta"]
            st.metric(
                "Δ VAA", 
                f"{delta_vaa:+.1f}°",
                delta=f"{delta_vaa:.1f}°",
                delta_color="off"
            )
            st.caption(f"Avg: {row['VertApprAngle_mean']:.1f}° (σ={row['VertApprAngle_std']:.1f})")
        
        with col3:
            st.markdown("#### HAA Delta")
            delta_haa = row["HAA_Delta"]
            st.metric(
                "Δ HAA", 
                f"{delta_haa:+.1f}°",
                delta=f"{delta_haa:.1f}°",
                delta_color="off"
            )
            st.caption(f"Avg: {row['HorzApprAngle_mean']:.1f}° (σ={row['HorzApprAngle_std']:.1f})")
        
        col4, col5, col6 = st.columns(3)
        
        with col4:
            st.markdown("#### IVB Delta")
            delta_ivb = row["IVB_Delta"]
            st.metric(
                "Δ IVB", 
                f"{delta_ivb:+.1f} in",
                delta=f"{delta_ivb:.1f} in",
                delta_color="off"
            )
            st.caption(f"Avg: {row['InducedVertBreak_mean']:.1f} in")
        
        with col5:
            st.markdown("#### HB Delta")
            delta_hb = row["HB_Delta"]
            st.metric(
                "Δ HB", 
                f"{delta_hb:+.1f} in",
                delta=f"{delta_hb:.1f} in",
                delta_color="off"
            )
            st.caption(f"Avg: {row['HorzBreak_mean']:.1f} in")
        
        with col6:
            st.markdown("#### Spin Delta")
            delta_spin = row["Spin_Delta"]
            st.metric(
                "Δ Spin", 
                f"{delta_spin:+.0f} rpm",
                delta=f"{delta_spin:.0f} rpm",
                delta_color="off"
            )
            st.caption(f"Avg: {row['SpinRate_mean']:.0f} rpm")

st.markdown("---")

# ---------- DELTA VISUALIZATIONS ----------
st.markdown("### 📈 Delta Comparison Charts")

# Prepare data for plotting
plot_data = delta_stats[["TaggedPitchType", "Velo_Delta", "VAA_Delta", "HAA_Delta"]].copy()

col1, col2 = st.columns(2)

with col1:
    # Velocity Delta Bar Chart
    fig_velo = px.bar(
        plot_data,
        x="TaggedPitchType",
        y="Velo_Delta",
        title=f"Velocity Delta vs {fastball}",
        color="TaggedPitchType",
        color_discrete_map=pitch_type_colors,
        text="Velo_Delta"
    )
    fig_velo.update_traces(texttemplate='%{text:+.1f} mph', textposition='outside')
    fig_velo.update_layout(
        showlegend=False,
        yaxis_title="Δ Velocity (mph)",
        xaxis_title="",
        height=400,
        plot_bgcolor="rgba(18,26,42,0.5)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    fig_velo.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    st.plotly_chart(fig_velo, use_container_width=True)

with col2:
    # VAA Delta Bar Chart
    fig_vaa = px.bar(
        plot_data,
        x="TaggedPitchType",
        y="VAA_Delta",
        title=f"VAA Delta vs {fastball}",
        color="TaggedPitchType",
        color_discrete_map=pitch_type_colors,
        text="VAA_Delta"
    )
    fig_vaa.update_traces(texttemplate='%{text:+.1f}°', textposition='outside')
    fig_vaa.update_layout(
        showlegend=False,
        yaxis_title="Δ VAA (degrees)",
        xaxis_title="",
        height=400,
        plot_bgcolor="rgba(18,26,42,0.5)",
        paper_bgcolor="rgba(0,0,0,0)",
    )
    fig_vaa.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    st.plotly_chart(fig_vaa, use_container_width=True)

# HAA Delta Bar Chart (full width)
fig_haa = px.bar(
    plot_data,
    x="TaggedPitchType",
    y="HAA_Delta",
    title=f"HAA Delta vs {fastball}",
    color="TaggedPitchType",
    color_discrete_map=pitch_type_colors,
    text="HAA_Delta"
)
fig_haa.update_traces(texttemplate='%{text:+.1f}°', textposition='outside')
fig_haa.update_layout(
    showlegend=False,
    yaxis_title="Δ HAA (degrees)",
    xaxis_title="",
    height=400,
    plot_bgcolor="rgba(18,26,42,0.5)",
    paper_bgcolor="rgba(0,0,0,0)",
)
fig_haa.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
st.plotly_chart(fig_haa, use_container_width=True)

# ---------- DELTA SUMMARY TABLE ----------
st.markdown("### 📋 Delta Summary Table")

summary_table = delta_stats[[
    "TaggedPitchType", "ReleaseVelo_count", 
    "Velo_Delta", "VAA_Delta", "HAA_Delta",
    "IVB_Delta", "HB_Delta", "Spin_Delta"
]].copy()

summary_table.columns = [
    "Pitch Type", "Count", 
    "Δ Velo (mph)", "Δ VAA (°)", "Δ HAA (°)",
    "Δ IVB (in)", "Δ HB (in)", "Δ Spin (rpm)"
]

# Format the numbers
summary_table["Δ Velo (mph)"] = summary_table["Δ Velo (mph)"].apply(lambda x: f"{x:+.1f}")
summary_table["Δ VAA (°)"] = summary_table["Δ VAA (°)"].apply(lambda x: f"{x:+.1f}")
summary_table["Δ HAA (°)"] = summary_table["Δ HAA (°)"].apply(lambda x: f"{x:+.1f}")
summary_table["Δ IVB (in)"] = summary_table["Δ IVB (in)"].apply(lambda x: f"{x:+.1f}")
summary_table["Δ HB (in)"] = summary_table["Δ HB (in)"].apply(lambda x: f"{x:+.1f}")
summary_table["Δ Spin (rpm)"] = summary_table["Δ Spin (rpm)"].apply(lambda x: f"{x:+.0f}")

st.dataframe(summary_table, use_container_width=True, hide_index=True)

# ---------- INTERPRETATION GUIDE ----------
with st.expander("📖 How to Interpret Deltas"):
    st.markdown("""
    ### Understanding Delta Values
    
    **Deltas (Δ) show the difference between a secondary pitch and the fastball:**
    - **Positive (+)**: Secondary pitch has MORE of this metric than fastball
    - **Negative (-)**: Secondary pitch has LESS of this metric than fastball
    
    ### What Good Deltas Look Like:
    
    #### ChangeUp:
    - **Velocity**: -8 to -15 mph (slower than fastball)
    - **VAA**: -1 to +2° (similar or slightly flatter angle)
    - **HAA**: ±2° (similar horizontal angle for deception)
    - Goal: Mimic fastball tunnel, arrive slower
    
    #### Slider:
    - **Velocity**: -5 to -12 mph
    - **VAA**: +1 to +4° (flatter approach)
    - **HAA**: +3 to +8° (more horizontal movement)
    - Goal: Late horizontal break, different angle
    
    #### Curveball:
    - **Velocity**: -10 to -18 mph
    - **VAA**: +2 to +6° (much flatter, more "hump")
    - **HAA**: ±3° (can vary based on grip)
    - Goal: Big vertical drop, slower speed
    
    #### Cutter:
    - **Velocity**: -2 to -6 mph (close to fastball)
    - **VAA**: ±1° (very similar to fastball)
    - **HAA**: +2 to +5° (slight horizontal cut)
    - Goal: Fastball-like with late cut
    
    ### Key Concepts:
    
    **Tunneling**: Secondary pitches with similar VAA and HAA to the fastball (small deltas) 
    will "tunnel" better, making it harder for batters to distinguish them early.
    
    **Velocity Separation**: Larger velocity deltas create more timing disruption, but too 
    large can tip off the pitch type.
    
    **Angle Separation**: Different VAA/HAA creates different visual looks, but extreme 
    differences can make pitches easier to identify.
    """)

# ---------- PITCH PAIRS ANALYSIS ----------
st.markdown("---")
st.markdown("### 🎯 Pitch Pair Tunneling Analysis")

# Calculate tunneling scores (smaller delta = better tunneling)
if len(delta_stats) > 0:
    st.caption("Lower scores indicate better tunneling (pitches look similar out of hand)")
    
    for idx, row in delta_stats.iterrows():
        pitch_type = row["TaggedPitchType"]
        
        # Tunneling score: sqrt(VAA_delta^2 + HAA_delta^2)
        tunnel_score = np.sqrt(row["VAA_Delta"]**2 + row["HAA_Delta"]**2)
        
        col1, col2, col3 = st.columns([2, 1, 2])
        
        with col1:
            st.markdown(f"**{fastball} → {pitch_type}**")
        
        with col2:
            st.metric("Tunnel Score", f"{tunnel_score:.2f}°")
        
        with col3:
            if tunnel_score < 2:
                st.success("🎯 Excellent tunneling")
            elif tunnel_score < 4:
                st.info("✓ Good tunneling")
            elif tunnel_score < 6:
                st.warning("⚠ Moderate tunneling")
            else:
                st.error("❌ Poor tunneling")
