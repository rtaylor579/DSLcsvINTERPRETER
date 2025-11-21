import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

from utils.ui import app_header
from utils import data_io
from utils.i18n import t, language_selector

st.set_page_config(page_title="Pitch Laboratory • DSL Pitching", page_icon="🧪", layout="wide")
app_header()
language_selector()
st.subheader("Hypothetical Pitch Laboratory")

st.markdown("""
**Experiment with pitch characteristics and see predicted outcomes.**  
Adjust metrics using fine-grained controls and visualize how similar pitches performed.
""")

# Load data
data_store = st.session_state.get("data_store", {})
pitches = data_store.get("pitches.csv", pd.DataFrame())
roster = data_store.get("roster.csv", pd.DataFrame())

if pitches.empty:
    st.warning("No pitches.csv loaded yet. Go to Home and load CSVs.")
    st.stop()

# Clean numeric columns
numeric_cols = ["ReleaseVelo", "InducedVertBreak", "HorzBreak", "VertApprAngle", "HorzApprAngle", "Extension", "SpinRate"]
for col in numeric_cols:
    if col in pitches.columns:
        pitches[col] = pd.to_numeric(pitches[col], errors="coerce")

# Calculate Miss% for each pitch
pitches['Miss%'] = pitches['IsMiss'] * 100
pitches['Swing%'] = pitches['IsSwing'] * 100
pitches['InZone%'] = pitches['IsInZone'] * 100

# ---------- SIDEBAR: FILTERS ----------
with st.sidebar:
    st.header("Select Base Pitcher")
    
    # Filter to DSL players only (exclude MLB reference data)
    player_pitches_for_selection = pitches.copy()
    if 'DataSource' in pitches.columns:
        player_pitches_for_selection = pitches[pitches['DataSource'] == 'DSL'].copy()
    
    # Player selection (DSL only)
    players = sorted([(pid, name) for pid, name in zip(player_pitches_for_selection["PitcherID"].dropna().unique(), 
                                                         player_pitches_for_selection["PitcherName"].dropna().unique())], 
                     key=lambda x: str(x[1]))
    
    if not players:
        st.error("No DSL players found in data")
        st.stop()
    
    player_names = [name for pid, name in players]
    sel_player_name = st.selectbox("Pitcher", player_names)
    
    # Get selected player's ID
    sel_player_id = [pid for pid, name in players if name == sel_player_name][0]
    
    # Pitch type selection
    player_pitches = pitches[pitches["PitcherID"] == sel_player_id]
    pitch_types = sorted(player_pitches["TaggedPitchType"].dropna().unique())
    
    if not pitch_types:
        st.error("No pitch types found for this player")
        st.stop()
    
    sel_pitch_type = st.selectbox("Pitch Type", pitch_types)
    
    st.markdown("---")
    
    # Hexbin visualization controls
    st.header("Hexbin Visualization")
    
    # Available metrics for x/y axes
    metric_options_all = {
        "Velocity (mph)": "ReleaseVelo",
        "Induced Vert Break (in)": "InducedVertBreak",
        "Horiz Break (in)": "HorzBreak",
        "Vert Approach Angle (°)": "VertApprAngle",
        "Horiz Approach Angle (°)": "HorzApprAngle",
        "Extension (ft)": "Extension",
        "Spin Rate (rpm)": "SpinRate"
    }
    
    # Filter to only metrics that have data (>10% non-null)
    metric_options = {}
    missing_metrics = []
    for display_name, col_name in metric_options_all.items():
        if col_name in player_pitches.columns:
            non_null_pct = player_pitches[col_name].notna().mean()
            if non_null_pct > 0.1:  # At least 10% data available
                metric_options[display_name] = col_name
            else:
                missing_metrics.append(display_name)
    
    if missing_metrics:
        st.info(f"Note: {', '.join(missing_metrics)} not available for this dataset")
    
    x_var_display = st.selectbox("X-Axis", list(metric_options.keys()), index=0)
    y_var_display = st.selectbox("Y-Axis", list(metric_options.keys()), index=min(1, len(metric_options)-1))
    
    x_var = metric_options[x_var_display]
    y_var = metric_options[y_var_display]
    
    # Color-coding metric
    color_metric = st.selectbox("Color by", ["Miss%", "Swing%", "InZone%"], index=0)
    
    st.markdown("---")
    st.caption("Click on the hexbin plot to see details about pitches in that region")

# Filter to selected player and pitch type
df = player_pitches[player_pitches["TaggedPitchType"] == sel_pitch_type].copy()

if df.empty:
    st.warning(f"No {sel_pitch_type} pitches found for {sel_player_name}")
    st.stop()

# Calculate current averages
current_stats = {
    "ReleaseVelo": df["ReleaseVelo"].mean(),
    "InducedVertBreak": df["InducedVertBreak"].mean(),
    "HorzBreak": df["HorzBreak"].mean(),
    "VertApprAngle": df["VertApprAngle"].mean(),
    "HorzApprAngle": df["HorzApprAngle"].mean(),
    "Extension": df["Extension"].mean(),
    "SpinRate": df["SpinRate"].mean(),
    "Miss%": df["IsMiss"].mean() * 100,
    "Swing%": df["IsSwing"].mean() * 100,
    "InZone%": df["IsInZone"].mean() * 100,
    "Count": len(df)
}

# ---------- MAIN LAYOUT ----------
col1, col2 = st.columns([2, 1])

with col2:
    st.markdown("### Current Characteristics")
    st.markdown(f"**{sel_player_name}** • **{sel_pitch_type}**")
    st.markdown(f"*Based on {current_stats['Count']} pitches*")
    st.markdown("---")
    
    # Display current stats in a clean format
    metrics_display = {
        "Velocity": (current_stats["ReleaseVelo"], "mph"),
        "Induced Vert Break": (current_stats["InducedVertBreak"], "in"),
        "Horiz Break": (current_stats["HorzBreak"], "in"),
        "Vert Approach Angle": (current_stats["VertApprAngle"], "°"),
        "Horiz Approach Angle": (current_stats["HorzApprAngle"], "°"),
        "Extension": (current_stats["Extension"], "ft"),
        "Spin Rate": (current_stats["SpinRate"], "rpm")
    }
    
    for label, (value, unit) in metrics_display.items():
        if not pd.isna(value):
            st.metric(label, f"{value:.1f} {unit}")
    
    st.markdown("---")
    st.markdown("### Current Outcomes")
    
    outcome_cols = st.columns(2)
    with outcome_cols[0]:
        st.metric("Miss%", f"{current_stats['Miss%']:.1f}%")
        st.metric("Swing%", f"{current_stats['Swing%']:.1f}%")
    with outcome_cols[1]:
        st.metric("InZone%", f"{current_stats['InZone%']:.1f}%")

with col1:
    st.markdown("### Hexbin Heat Map")
    
    # Filter all pitches for selected pitch type (not just player) for population data
    all_pitch_type_base = pitches[pitches["TaggedPitchType"] == sel_pitch_type].copy()
    all_pitch_type_base = all_pitch_type_base.dropna(subset=[x_var, y_var, 'IsMiss'])
    
    if len(all_pitch_type_base) < 10:
        st.warning(f"Not enough {sel_pitch_type} data across all pitchers to generate hexbin plot (need at least 10 pitches)")
        st.stop()
    
    # Create a separate copy for hexbin (will be modified with bins)
    all_pitch_type = all_pitch_type_base.copy()
    
    # Create hexbin aggregation manually using pd.cut for binning
    # Determine bin counts (aim for ~15-20 bins on each axis)
    n_bins_x = min(15, int(np.sqrt(len(all_pitch_type))))
    n_bins_y = min(15, int(np.sqrt(len(all_pitch_type))))
    
    # Create bins
    all_pitch_type['x_bin'] = pd.cut(all_pitch_type[x_var], bins=n_bins_x)
    all_pitch_type['y_bin'] = pd.cut(all_pitch_type[y_var], bins=n_bins_y)
    
    # Calculate bin centers and aggregate
    all_pitch_type['x_center'] = all_pitch_type['x_bin'].apply(lambda x: x.mid if pd.notna(x) else np.nan)
    all_pitch_type['y_center'] = all_pitch_type['y_bin'].apply(lambda x: x.mid if pd.notna(x) else np.nan)
    
    # Group by bins and calculate outcomes
    hexbin_data = all_pitch_type.groupby(['x_center', 'y_center']).agg({
        'IsMiss': lambda x: (x.mean() * 100),  # Miss%
        'IsSwing': lambda x: (x.mean() * 100),  # Swing%
        'IsInZone': lambda x: (x.mean() * 100),  # InZone%
        x_var: 'count'  # Count of pitches in bin
    }).reset_index()
    
    hexbin_data.columns = ['x_center', 'y_center', 'Miss%', 'Swing%', 'InZone%', 'Count']
    
    # Filter out bins with too few pitches (need at least 3 for reliability)
    hexbin_data = hexbin_data[hexbin_data['Count'] >= 3]
    
    if hexbin_data.empty:
        st.warning("Not enough data to create hexbin visualization")
        st.stop()
    
    # Create hexbin-style scatter plot
    fig = go.Figure()
    
    # Add hexbin data as scatter with size based on count
    # Normalize size: use log scale to handle large MLB counts
    max_count = hexbin_data['Count'].max()
    min_count = hexbin_data['Count'].min()
    if max_count > 100:
        # For large datasets (with MLB), use log scale
        normalized_size = np.log1p(hexbin_data['Count']) / np.log1p(max_count) * 30 + 5
    else:
        # For small datasets (DSL only), use linear scale
        normalized_size = (hexbin_data['Count'] - min_count) / (max_count - min_count) * 25 + 5
    
    fig.add_trace(go.Scatter(
        x=hexbin_data['x_center'],
        y=hexbin_data['y_center'],
        mode='markers',
        marker=dict(
            size=normalized_size,
            color=hexbin_data[color_metric],
            colorscale='RdYlGn' if color_metric == 'Miss%' else 'Viridis',
            showscale=True,
            colorbar=dict(title=color_metric),
            line=dict(width=0.5, color='white'),
            opacity=0.8
        ),
        text=[
            f"<b>{x_var_display}:</b> {x:.1f}<br>"
            f"<b>{y_var_display}:</b> {y:.1f}<br>"
            f"<b>Miss%:</b> {m:.1f}%<br>"
            f"<b>Swing%:</b> {s:.1f}%<br>"
            f"<b>InZone%:</b> {z:.1f}%<br>"
            f"<b>Pitches:</b> {int(c)}"
            for x, y, m, s, z, c in zip(
                hexbin_data['x_center'],
                hexbin_data['y_center'],
                hexbin_data['Miss%'],
                hexbin_data['Swing%'],
                hexbin_data['InZone%'],
                hexbin_data['Count']
            )
        ],
        hovertemplate='%{text}<extra></extra>',
        name='Pitch Regions'
    ))
    
    # Add current player's average as a red star
    fig.add_trace(go.Scatter(
        x=[current_stats[x_var]],
        y=[current_stats[y_var]],
        mode='markers',
        marker=dict(
            size=20,
            color='red',
            symbol='star',
            line=dict(width=2, color='white')
        ),
        name=f"{sel_player_name}'s Average",
        text=f"<b>{sel_player_name}'s Current {sel_pitch_type}</b><br>"
             f"{x_var_display}: {current_stats[x_var]:.1f}<br>"
             f"{y_var_display}: {current_stats[y_var]:.1f}<br>"
             f"Miss%: {current_stats['Miss%']:.1f}%",
        hovertemplate='%{text}<extra></extra>'
    ))
    
    # Set reasonable axis ranges based on data
    x_min, x_max = all_pitch_type_base[x_var].quantile([0.01, 0.99])
    y_min, y_max = all_pitch_type_base[y_var].quantile([0.01, 0.99])
    
    # Add some padding (5% on each side)
    x_padding = (x_max - x_min) * 0.05
    y_padding = (y_max - y_min) * 0.05
    
    fig.update_layout(
        xaxis_title=x_var_display,
        yaxis_title=y_var_display,
        xaxis=dict(range=[x_min - x_padding, x_max + x_padding]),
        yaxis=dict(range=[y_min - y_padding, y_max + y_padding]),
        title=f"{sel_pitch_type} Population: {color_metric} by Characteristics",
        hovermode='closest',
        height=600,
        showlegend=True,
        plot_bgcolor='rgba(240,240,240,0.5)'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption(f"Red star shows {sel_player_name}'s current average. Larger circles = more pitches in that region.")
    
    # Show data source breakdown if we have both DSL and MLB
    if 'DataSource' in all_pitch_type_base.columns:
        source_counts = all_pitch_type_base['DataSource'].value_counts()
        dsl_count = source_counts.get('DSL', 0)
        mlb_count = source_counts.get('MLB', 0)
        if mlb_count > 0 and dsl_count > 0:
            st.caption(f"Population: {len(all_pitch_type_base):,} {sel_pitch_type} pitches ({dsl_count:,} DSL + {mlb_count:,} MLB)")
        elif mlb_count > 0:
            st.caption(f"Population: {len(all_pitch_type_base):,} {sel_pitch_type} pitches (MLB reference data)")
        else:
            st.caption(f"Population: {len(all_pitch_type_base):,} {sel_pitch_type} pitches (DSL)")
    else:
        st.caption(f"This shows {len(all_pitch_type_base):,} total {sel_pitch_type} pitches.")

# ---------- ADJUSTMENT CONTROLS ----------
st.markdown("---")
st.markdown("### Hypothetical Adjustments")
st.markdown("Adjust the pitch characteristics below to see predicted outcomes based on similar pitches.")

# Create adjustment controls in columns
adj_col1, adj_col2, adj_col3 = st.columns(3)

# Initialize session state for adjustments
if 'adjustments' not in st.session_state:
    st.session_state.adjustments = {
        "ReleaseVelo": 0,
        "InducedVertBreak": 0,
        "HorzBreak": 0,
        "VertApprAngle": 0,
        "HorzApprAngle": 0,
        "Extension": 0
    }

with adj_col1:
    st.markdown("#### Velocity")
    velo_adj = st.number_input(
        "Adjustment (mph)",
        min_value=-10.0,
        max_value=10.0,
        value=0.0,
        step=1.0,
        key="velo_adj"
    )
    st.session_state.adjustments["ReleaseVelo"] = velo_adj
    new_velo = current_stats["ReleaseVelo"] + velo_adj
    st.metric("New Velocity", f"{new_velo:.1f} mph", f"{velo_adj:+.1f} mph")
    
    st.markdown("#### Induced Vert Break")
    ivb_adj = st.number_input(
        "Adjustment (inches)",
        min_value=-10.0,
        max_value=10.0,
        value=0.0,
        step=1.0,
        key="ivb_adj"
    )
    st.session_state.adjustments["InducedVertBreak"] = ivb_adj
    new_ivb = current_stats["InducedVertBreak"] + ivb_adj
    st.metric("New IVB", f"{new_ivb:.1f} in", f"{ivb_adj:+.1f} in")

with adj_col2:
    st.markdown("#### Horiz Break")
    hb_adj = st.number_input(
        "Adjustment (inches)",
        min_value=-10.0,
        max_value=10.0,
        value=0.0,
        step=1.0,
        key="hb_adj"
    )
    st.session_state.adjustments["HorzBreak"] = hb_adj
    new_hb = current_stats["HorzBreak"] + hb_adj
    st.metric("New HB", f"{new_hb:.1f} in", f"{hb_adj:+.1f} in")
    
    st.markdown("#### Vert Approach Angle")
    vaa_adj = st.number_input(
        "Adjustment (degrees)",
        min_value=-5.0,
        max_value=5.0,
        value=0.0,
        step=0.2,
        key="vaa_adj"
    )
    st.session_state.adjustments["VertApprAngle"] = vaa_adj
    new_vaa = current_stats["VertApprAngle"] + vaa_adj
    st.metric("New VAA", f"{new_vaa:.1f}°", f"{vaa_adj:+.1f}°")

with adj_col3:
    st.markdown("#### Horiz Approach Angle")
    haa_adj = st.number_input(
        "Adjustment (degrees)",
        min_value=-5.0,
        max_value=5.0,
        value=0.0,
        step=0.2,
        key="haa_adj"
    )
    st.session_state.adjustments["HorzApprAngle"] = haa_adj
    new_haa = current_stats["HorzApprAngle"] + haa_adj
    st.metric("New HAA", f"{new_haa:.1f}°", f"{haa_adj:+.1f}°")
    
    st.markdown("#### Extension")
    ext_adj = st.number_input(
        "Adjustment (feet)",
        min_value=-2.0,
        max_value=2.0,
        value=0.0,
        step=0.1,
        key="ext_adj"
    )
    st.session_state.adjustments["Extension"] = ext_adj
    new_ext = current_stats["Extension"] + ext_adj
    st.metric("New Extension", f"{new_ext:.1f} ft", f"{ext_adj:+.1f} ft")

# Reset button
if st.button("Reset All Adjustments"):
    for key in st.session_state.adjustments:
        st.session_state.adjustments[key] = 0
    st.rerun()

# ---------- PREDICTED OUTCOMES ----------
st.markdown("---")
st.markdown("### Predicted Outcomes")

# Check if any adjustments have been made
has_adjustments = any(v != 0 for v in st.session_state.adjustments.values())

if not has_adjustments:
    st.info("Make adjustments above to see predicted outcomes based on similar pitches in the database.")
else:
    # Define search tolerances (how close is "similar"?)
    tolerances = {
        "ReleaseVelo": 2.0,  # ±2 mph
        "InducedVertBreak": 3.0,  # ±3 inches
        "HorzBreak": 3.0,  # ±3 inches
        "VertApprAngle": 1.0,  # ±1 degree
        "HorzApprAngle": 1.0,  # ±1 degree
        "Extension": 0.5  # ±0.5 feet
    }
    
    # Find similar pitches in the entire dataset (use base data without bins)
    similar_mask = pd.Series([True] * len(all_pitch_type_base), index=all_pitch_type_base.index)
    
    for metric, adjustment in st.session_state.adjustments.items():
        target_value = current_stats[metric] + adjustment
        tolerance = tolerances[metric]
        similar_mask &= (
            (all_pitch_type_base[metric] >= target_value - tolerance) &
            (all_pitch_type_base[metric] <= target_value + tolerance)
        )
    
    similar_pitches = all_pitch_type_base[similar_mask]
    
    if len(similar_pitches) < 5:
        # Try expanding search with 2x tolerance
        similar_mask = pd.Series([True] * len(all_pitch_type_base), index=all_pitch_type_base.index)
        for metric, adjustment in st.session_state.adjustments.items():
            target_value = current_stats[metric] + adjustment
            tolerance = tolerances[metric] * 2  # Double the tolerance
            similar_mask &= (
                (all_pitch_type_base[metric] >= target_value - tolerance) &
                (all_pitch_type_base[metric] <= target_value + tolerance)
            )
        similar_pitches = all_pitch_type_base[similar_mask]
        
        if len(similar_pitches) < 3:
            st.warning("Not enough similar pitches found in database with these characteristics. Try smaller adjustments.")
            st.caption(f"Only {len(similar_pitches)} similar pitches found. Need at least 5 for reliable prediction.")
            st.stop()
        else:
            st.info(f"Using expanded search tolerance (found {len(similar_pitches)} similar pitches)")
    
    # Calculate predicted outcomes
    predicted_stats = {
        "Miss%": similar_pitches["IsMiss"].mean() * 100,
        "Swing%": similar_pitches["IsSwing"].mean() * 100,
        "InZone%": similar_pitches["IsInZone"].mean() * 100,
        "Count": len(similar_pitches)
    }
    
    # Confidence rating
    if predicted_stats["Count"] >= 50:
        confidence = "★★★★★ Excellent"
        confidence_color = "green"
    elif predicted_stats["Count"] >= 30:
        confidence = "★★★★☆ Very Good"
        confidence_color = "green"
    elif predicted_stats["Count"] >= 15:
        confidence = "★★★☆☆ Good"
        confidence_color = "orange"
    elif predicted_stats["Count"] >= 5:
        confidence = "★★☆☆☆ Fair"
        confidence_color = "orange"
    else:
        confidence = "★☆☆☆☆ Limited"
        confidence_color = "red"
    
    # Display predictions
    pred_col1, pred_col2 = st.columns([2, 1])
    
    with pred_col1:
        st.markdown(f"**Based on {predicted_stats['Count']} similar pitches**")
        st.markdown(f"**Confidence:** :{confidence_color}[{confidence}]")
        
        # Comparison metrics
        outcome_comparison = st.columns(3)
        
        with outcome_comparison[0]:
            delta_miss = predicted_stats["Miss%"] - current_stats["Miss%"]
            st.metric(
                "Predicted Miss%",
                f"{predicted_stats['Miss%']:.1f}%",
                f"{delta_miss:+.1f}%",
                delta_color="normal"
            )
        
        with outcome_comparison[1]:
            delta_swing = predicted_stats["Swing%"] - current_stats["Swing%"]
            st.metric(
                "Predicted Swing%",
                f"{predicted_stats['Swing%']:.1f}%",
                f"{delta_swing:+.1f}%",
                delta_color="normal"
            )
        
        with outcome_comparison[2]:
            delta_zone = predicted_stats["InZone%"] - current_stats["InZone%"]
            st.metric(
                "Predicted InZone%",
                f"{predicted_stats['InZone%']:.1f}%",
                f"{delta_zone:+.1f}%",
                delta_color="normal"
            )
    
    with pred_col2:
        # Show search criteria
        st.markdown("**Search Criteria:**")
        for metric, adjustment in st.session_state.adjustments.items():
            if adjustment != 0:
                target = current_stats[metric] + adjustment
                tol = tolerances[metric]
                metric_name = metric.replace("Release", "").replace("Induced", "").replace("Vert", "V").replace("Horz", "H")
                st.caption(f"{metric_name}: {target:.1f} (±{tol:.1f})")
    
    # Visualization: Before vs After
    st.markdown("#### Outcome Comparison")
    
    comparison_df = pd.DataFrame({
        'Metric': ['Miss%', 'Swing%', 'InZone%'],
        'Current': [current_stats['Miss%'], current_stats['Swing%'], current_stats['InZone%']],
        'Predicted': [predicted_stats['Miss%'], predicted_stats['Swing%'], predicted_stats['InZone%']]
    })
    
    fig_comparison = go.Figure()
    
    fig_comparison.add_trace(go.Bar(
        name='Current',
        x=comparison_df['Metric'],
        y=comparison_df['Current'],
        marker_color='lightblue'
    ))
    
    fig_comparison.add_trace(go.Bar(
        name='Predicted',
        x=comparison_df['Metric'],
        y=comparison_df['Predicted'],
        marker_color='coral'
    ))
    
    fig_comparison.update_layout(
        barmode='group',
        yaxis_title='Percentage',
        height=300,
        showlegend=True
    )
    
    st.plotly_chart(fig_comparison, use_container_width=True)
    
    # Show sample of similar pitches
    with st.expander(f"View {len(similar_pitches)} Similar Pitches"):
        display_cols = ['PitcherName', 'Date', 'ReleaseVelo', 'InducedVertBreak', 'HorzBreak', 
                       'VertApprAngle', 'HorzApprAngle', 'Extension', 'IsMiss', 'IsSwing', 'IsInZone']
        available_cols = [col for col in display_cols if col in similar_pitches.columns]
        st.dataframe(similar_pitches[available_cols].head(20), use_container_width=True)

# ---------- INTERPRETATION GUIDE ----------
with st.expander("How to Use This Tool"):
    st.markdown("""
    **Hexbin Heat Map:**
    - Each circle represents a region of pitch characteristics
    - Larger circles = more pitches in that region
    - Color indicates the outcome metric (Miss%, Swing%, or InZone%)
    - Red star shows your selected pitcher's current average
    
    **Making Adjustments:**
    - Use the number inputs to adjust each characteristic
    - Fine-grained controls: 1 mph for velocity, 1" for movement, 0.2° for angles
    - The tool searches for similar pitches in the database
    
    **Understanding Predictions:**
    - Predictions are based on actual outcomes of similar pitches
    - Confidence rating based on sample size:
        - ★★★★★ (50+): Very reliable
        - ★★★★☆ (30-49): Reliable
        - ★★★☆☆ (15-29): Moderately reliable
        - ★★☆☆☆ (5-14): Use with caution
        - ★☆☆☆☆ (<5): Not enough data
    
    **Tips:**
    - Start with small adjustments (±1-2 mph, ±1-2 inches)
    - Toggle x/y axes to explore different relationships
    - Compare to high-Miss% regions on the hexbin plot
    - Use this to plan pitch development goals
    """)
