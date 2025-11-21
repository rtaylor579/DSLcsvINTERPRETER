import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

from utils.ui import app_header
from utils import data_io
from utils.i18n import t, language_selector
from utils import mlb_matching

st.set_page_config(page_title="MLB Comps • DSL Pitching", page_icon="⚾", layout="wide")
app_header()
language_selector()
st.subheader("MLB Pitcher Comparisons")

st.markdown("""
Compare DSL pitchers to MLB pitchers with similar release mechanics. 
Matching is based on **Euclidean distance** using Extension, Release Side (RelX), and Release Height (RelZ).
""")

# Load data
data_store = st.session_state.get("data_store", {})
pitches = data_store.get("pitches.csv", pd.DataFrame())
roster = data_store.get("roster.csv", pd.DataFrame())

if pitches.empty:
    st.warning("No pitches.csv loaded yet. Go to Home and load CSVs.")
    st.stop()

# Load MLB reference data
mlb_ref_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "mlb_reference.csv")
if not os.path.exists(mlb_ref_path):
    st.error("MLB reference data not found at: " + mlb_ref_path)
    st.info("Expected file: C:\\SmithMachine\\mlb_reference.csv")
    st.stop()

mlb_reference = pd.read_csv(mlb_ref_path)
st.sidebar.success(f"✓ Loaded {len(mlb_reference):,} MLB pitchers")
st.sidebar.caption(f"📊 Enhanced with velocity & miss rate data")
st.sidebar.caption(f"🤝 Matches RHP→RHP, LHP→LHP")

# Calculate DSL pitcher averages (with handedness from roster)
with st.spinner("Calculating DSL pitcher averages..."):
    dsl_pitcher_avgs = mlb_matching.calculate_dsl_pitcher_averages(pitches, roster)

st.sidebar.info(f"📊 {len(dsl_pitcher_avgs):,} DSL pitchers with release data")

# ---------- FILTERS ----------
with st.sidebar:
    st.header("Select Pitcher")
    
    # Sort by pitch count
    dsl_pitcher_avgs_sorted = dsl_pitcher_avgs.sort_values('Pitches', ascending=False)
    
    pitcher_options = [
        f"{row['PitcherName']} ({int(row['Pitches'])} pitches)" 
        for _, row in dsl_pitcher_avgs_sorted.iterrows()
    ]
    
    selected_display = st.selectbox("DSL Pitcher", pitcher_options)
    
    # Extract pitcher name from selection
    selected_pitcher_name = selected_display.split(' (')[0]
    selected_pitcher = dsl_pitcher_avgs_sorted[
        dsl_pitcher_avgs_sorted['PitcherName'] == selected_pitcher_name
    ].iloc[0]
    
    st.markdown("---")
    st.caption(f"**Release Characteristics:**")
    st.caption(f"Throws: {selected_pitcher.get('Throws', 'Unknown')}")
    st.caption(f"Extension: {selected_pitcher['AvgExtension']:.2f} ft")
    st.caption(f"RelX (Side): {selected_pitcher['AvgRelX']:.2f} ft")
    st.caption(f"RelZ (Height): {selected_pitcher['AvgRelZ']:.2f} ft")

# ---------- FIND MLB COMPS ----------
with st.spinner(f"Finding MLB comps for {selected_pitcher_name}..."):
    # Get handedness (with fallback)
    dsl_throws = selected_pitcher.get('Throws', None)
    if pd.isna(dsl_throws):
        dsl_throws = None
    
    # Pass the actual values including handedness
    top_comps = mlb_matching.find_closest_mlb_comps(
        selected_pitcher['AvgExtension'],
        selected_pitcher['AvgRelX'],
        selected_pitcher['AvgRelZ'],
        selected_pitcher_name,
        dsl_throws,
        mlb_reference, 
        top_n=3
    )

# Debug info
st.sidebar.caption(f"🔍 Matching for: {selected_pitcher_name}")
st.sidebar.caption(f"Hand: {dsl_throws or 'Unknown'} | Ext: {selected_pitcher['AvgExtension']:.2f} | RelX: {selected_pitcher['AvgRelX']:.2f} | RelZ: {selected_pitcher['AvgRelZ']:.2f}")

# ---------- DISPLAY HEADER ----------
st.markdown(f"## {selected_pitcher_name} ({dsl_throws or 'Unknown'} Handed)")
st.markdown(f"**{int(selected_pitcher['Pitches'])} pitches** • "
            f"Ext: {selected_pitcher['AvgExtension']:.2f} ft • "
            f"RelX: {selected_pitcher['AvgRelX']:.2f} ft • "
            f"RelZ: {selected_pitcher['AvgRelZ']:.2f} ft")

if dsl_throws:
    st.info(f"🤝 Showing only {dsl_throws}-handed MLB pitchers for accurate comparison")

st.markdown("---")

# ---------- TOP 3 MLB COMPS ----------
st.markdown("### 🎯 Top 3 MLB Comparisons")

cols = st.columns(3)
for idx, (i, comp) in enumerate(top_comps.iterrows()):
    with cols[idx]:
        # Card styling
        similarity = comp['SimilarityScore']
        distance = comp['Distance']
        ext_diff = comp.get('ExtensionDiff', abs(comp['Extension'] - selected_pitcher['AvgExtension']))
        distance_3d = comp.get('Distance3D', distance)
        
        # Color based on similarity
        if similarity >= 90:
            color = "#48BB78"  # Green
            badge = "🟢 Excellent"
        elif similarity >= 75:
            color = "#4299E1"  # Blue
            badge = "🔵 Very Good"
        elif similarity >= 60:
            color = "#ED8936"  # Orange
            badge = "🟠 Good"
        else:
            color = "#E53E3E"  # Red
            badge = "🔴 Fair"
        
        # Get handedness and other info
        mlb_throws = comp.get('Throws', 'Unknown')
        fb_vel = comp.get('FBVel', None)
        fb_miss = comp.get('4S Miss%', None)
        sl_miss = comp.get('SL Miss%', None)
        ch_miss = comp.get('CH Miss%', None)
        
        # Build additional info
        additional_info = []
        if mlb_throws and mlb_throws != 'Unknown':
            additional_info.append(f"Throws: {mlb_throws}")
        if pd.notna(fb_vel):
            additional_info.append(f"FB Velo: {fb_vel} mph")
        if pd.notna(fb_miss) and str(fb_miss) != '-':
            additional_info.append(f"4S Miss: {fb_miss}")
        if pd.notna(sl_miss) and str(sl_miss) != '-':
            additional_info.append(f"SL Miss: {sl_miss}")
        if pd.notna(ch_miss) and str(ch_miss) != '-':
            additional_info.append(f"CH Miss: {ch_miss}")
        
        additional_html = "<br>".join(additional_info) if additional_info else ""
        
        st.markdown(f"""
        <div style='padding:20px; border:2px solid {color}; border-radius:10px; background:#0f1724; margin-bottom:10px;'>
            <h3 style='margin:0; color:{color};'>#{idx+1} {comp['player']}</h3>
            <p style='margin:5px 0; font-size:14px;'>{badge} Match</p>
            <p style='margin:5px 0; font-size:12px; color:#aaa;'>
                Similarity: <strong style='color:{color};'>{similarity:.1f}%</strong><br>
                Arm Slot Distance: <strong>{distance:.2f} ft</strong><br>
                Extension Diff: <strong>{ext_diff:.2f} ft</strong>
            </p>
            <hr style='margin:10px 0; border-color:#333;'>
            <p style='margin:5px 0; font-size:12px;'>
                Ext: {comp['Extension']:.2f} ft<br>
                RelX: {comp['RelX']/12:.2f} ft<br>
                RelZ: {comp['RelZ']/12:.2f} ft
            </p>
            {'<hr style="margin:10px 0; border-color:#333;">' if additional_html else ''}
            {f'<p style="margin:5px 0; font-size:11px; color:#8ab4f8;">{additional_html}</p>' if additional_html else ''}
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# ---------- RELEASE POINT COMPARISON ----------
st.markdown("### 📍 Release Point Comparison")

# Create 3D-ish scatter plot (RelX vs RelZ, size = Extension)
fig = go.Figure()

# Add MLB comps
for _, comp in top_comps.iterrows():
    fig.add_trace(go.Scatter(
        x=[comp['RelX'] / 12],  # Convert inches to feet for display
        y=[comp['RelZ'] / 12],  # Convert inches to feet for display
        mode='markers+text',
        marker=dict(
            size=comp['Extension'] * 3,  # Scale for visibility
            color='rgba(66, 153, 225, 0.6)',
            line=dict(color='#4299E1', width=2)
        ),
        text=comp['player'],
        textposition='top center',
        name=f"MLB: {comp['player']}",
        hovertemplate=(
            f"<b>{comp['player']}</b><br>"
            f"Extension: {comp['Extension']:.2f} ft<br>"
            f"RelX: {comp['RelX']/12:.2f} ft<br>"
            f"RelZ: {comp['RelZ']/12:.2f} ft<br>"
            "<extra></extra>"
        )
    ))

# Add DSL pitcher
fig.add_trace(go.Scatter(
    x=[selected_pitcher['AvgRelX']],
    y=[selected_pitcher['AvgRelZ']],
    mode='markers+text',
    marker=dict(
        size=selected_pitcher['AvgExtension'] * 3,
        color='rgba(206, 17, 65, 0.8)',
        line=dict(color='#CE1141', width=3)
    ),
    text=selected_pitcher_name,
    textposition='bottom center',
    name=f"DSL: {selected_pitcher_name}",
    hovertemplate=(
        f"<b>{selected_pitcher_name}</b><br>"
        f"Extension: {selected_pitcher['AvgExtension']:.2f} ft<br>"
        f"RelX: {selected_pitcher['AvgRelX']:.2f} ft<br>"
        f"RelZ: {selected_pitcher['AvgRelZ']:.2f} ft<br>"
        "<extra></extra>"
    )
))

fig.update_layout(
    title="Release Point (from catcher's view)<br><sub>Marker size = Extension</sub>",
    xaxis_title="Release Side (RelX) - feet",
    yaxis_title="Release Height (RelZ) - feet",
    hovermode='closest',
    showlegend=True,
    height=500,
    plot_bgcolor='#0A0F1E',
    paper_bgcolor='#0A0F1E',
    font=dict(color='#E6ECF2')
)

st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# ---------- ALL MLB PITCHERS DISTANCE PLOT ----------
st.markdown("### 📊 Distance to All MLB Pitchers")
st.markdown(f"Showing Euclidean distance from **{selected_pitcher_name}** to all {len(mlb_same_hand_df) if 'mlb_same_hand_df' in locals() else 'available'} {dsl_throws or 'same'}-handed MLB pitchers")

# Calculate distances for ALL MLB pitchers (same handedness)
with st.spinner("Calculating distances to all MLB pitchers..."):
    from utils.mlb_matching import normalize_handedness
    
    mlb_all = mlb_reference.copy()
    mlb_all['Extension'] = pd.to_numeric(mlb_all['Extension'], errors='coerce')
    mlb_all['RelX'] = pd.to_numeric(mlb_all['RelX'], errors='coerce')
    mlb_all['RelZ'] = pd.to_numeric(mlb_all['RelZ'], errors='coerce')
    mlb_all['RelX_feet'] = mlb_all['RelX'] / 12.0
    mlb_all['RelZ_feet'] = mlb_all['RelZ'] / 12.0
    
    # Get handedness
    if 'Hand' in mlb_all.columns:
        mlb_all['Throws'] = mlb_all['Hand'].apply(normalize_handedness)
    
    # Filter by handedness
    if dsl_throws:
        mlb_all = mlb_all[mlb_all['Throws'] == dsl_throws]
    
    mlb_all = mlb_all.dropna(subset=['Extension', 'RelX_feet', 'RelZ_feet'])
    
    # Calculate Euclidean distance (2D - arm slot only)
    mlb_all['ArmSlotDistance'] = mlb_all.apply(
        lambda row: np.sqrt(
            (selected_pitcher['AvgRelX'] - row['RelX_feet'])**2 +
            (selected_pitcher['AvgRelZ'] - row['RelZ_feet'])**2
        ),
        axis=1
    )
    
    # Also calculate with extension for comparison
    mlb_all['Distance3D'] = mlb_all.apply(
        lambda row: np.sqrt(
            (selected_pitcher['AvgExtension'] - row['Extension'])**2 +
            (selected_pitcher['AvgRelX'] - row['RelX_feet'])**2 +
            (selected_pitcher['AvgRelZ'] - row['RelZ_feet'])**2
        ),
        axis=1
    )

# Create scatter plot: RelX vs RelZ with distance as color
fig_all = go.Figure()

# Add all MLB pitchers
fig_all.add_trace(go.Scatter(
    x=mlb_all['RelX_feet'],
    y=mlb_all['RelZ_feet'],
    mode='markers',
    marker=dict(
        size=10,
        color=mlb_all['ArmSlotDistance'],
        colorscale='RdYlGn_r',  # Red (far) to Green (close)
        showscale=True,
        colorbar=dict(
            title="Arm Slot<br>Distance (ft)"
        ),
        line=dict(width=1, color='white')
    ),
    text=mlb_all['player'],
    customdata=np.column_stack((
        mlb_all['Extension'],
        mlb_all['ArmSlotDistance'],
        mlb_all['Distance3D']
    )),
    hovertemplate=(
        "<b>%{text}</b><br>"
        "RelX: %{x:.2f} ft<br>"
        "RelZ: %{y:.2f} ft<br>"
        "Extension: %{customdata[0]:.2f} ft<br>"
        "Arm Slot Distance: %{customdata[1]:.2f} ft<br>"
        "3D Distance: %{customdata[2]:.2f} ft<br>"
        "<extra></extra>"
    ),
    name=f"MLB {dsl_throws} Pitchers"
))

# Highlight top 3 comps
fig_all.add_trace(go.Scatter(
    x=top_comps['RelX_feet'] if 'RelX_feet' in top_comps.columns else top_comps['RelX']/12,
    y=top_comps['RelZ_feet'] if 'RelZ_feet' in top_comps.columns else top_comps['RelZ']/12,
    mode='markers+text',
    marker=dict(
        size=18,
        color='#4299E1',
        symbol='star',
        line=dict(width=3, color='white')
    ),
    text=['#1', '#2', '#3'],
    textposition='top center',
    textfont=dict(size=14, color='white', family='Arial Black'),
    customdata=top_comps['player'],
    hovertemplate=(
        "<b>TOP COMP: %{customdata}</b><br>"
        "RelX: %{x:.2f} ft<br>"
        "RelZ: %{y:.2f} ft<br>"
        "<extra></extra>"
    ),
    name="Top 3 Comps",
    showlegend=True
))

# Add DSL pitcher
fig_all.add_trace(go.Scatter(
    x=[selected_pitcher['AvgRelX']],
    y=[selected_pitcher['AvgRelZ']],
    mode='markers+text',
    marker=dict(
        size=25,
        color='#CE1141',
        symbol='diamond',
        line=dict(width=4, color='white')
    ),
    text=[selected_pitcher_name.split(',')[0]],  # Just last name
    textposition='bottom center',
    textfont=dict(size=12, color='#CE1141', family='Arial Black'),
    hovertemplate=(
        f"<b>{selected_pitcher_name} (DSL)</b><br>"
        f"RelX: {selected_pitcher['AvgRelX']:.2f} ft<br>"
        f"RelZ: {selected_pitcher['AvgRelZ']:.2f} ft<br>"
        f"Extension: {selected_pitcher['AvgExtension']:.2f} ft<br>"
        "<extra></extra>"
    ),
    name=f"DSL: {selected_pitcher_name}"
))

fig_all.update_layout(
    title=f"All MLB {dsl_throws}-Handed Pitchers by Release Point<br><sub>Color = Arm Slot Distance from {selected_pitcher_name} | ⭐ = Top 3 Comps</sub>",
    xaxis_title="Release Side (RelX) - feet",
    yaxis_title="Release Height (RelZ) - feet",
    hovermode='closest',
    height=600,
    plot_bgcolor='#0A0F1E',
    paper_bgcolor='#0A0F1E',
    font=dict(color='#E6ECF2'),
    showlegend=True,
    legend=dict(
        yanchor="top",
        y=0.99,
        xanchor="right",
        x=0.99,
        bgcolor='rgba(10, 15, 30, 0.8)'
    )
)

# Add quadrant lines for reference
fig_all.add_hline(y=selected_pitcher['AvgRelZ'], line_dash="dash", line_color="gray", opacity=0.3)
fig_all.add_vline(x=selected_pitcher['AvgRelX'], line_dash="dash", line_color="gray", opacity=0.3)

st.plotly_chart(fig_all, use_container_width=True)

# Statistics summary
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total MLB Pitchers", len(mlb_all))
with col2:
    closest_dist = mlb_all['ArmSlotDistance'].min()
    st.metric("Closest Match", f"{closest_dist:.2f} ft")
with col3:
    farthest_dist = mlb_all['ArmSlotDistance'].max()
    st.metric("Farthest Pitcher", f"{farthest_dist:.2f} ft")
with col4:
    avg_dist = mlb_all['ArmSlotDistance'].mean()
    st.metric("Average Distance", f"{avg_dist:.2f} ft")

# Analysis callout
closest_pitcher = mlb_all.loc[mlb_all['ArmSlotDistance'].idxmin()]
st.info(f"💡 **Closest arm slot:** {closest_pitcher['player']} at {closest_dist:.2f} ft")

with st.expander("🔍 Why these comps?"):
    st.markdown(f"""
    **{selected_pitcher_name}'s release point:**
    - RelX: {selected_pitcher['AvgRelX']:.2f} ft
    - RelZ: {selected_pitcher['AvgRelZ']:.2f} ft
    - Extension: {selected_pitcher['AvgExtension']:.2f} ft
    
    **Top comps have similar arm slot (RelX, RelZ):**
    """)
    
    for idx, comp in top_comps.iterrows():
        comp_relx = comp['RelX'] / 12 if 'RelX' in comp else comp.get('RelX_feet', 0)
        comp_relz = comp['RelZ'] / 12 if 'RelZ' in comp else comp.get('RelZ_feet', 0)
        st.markdown(f"""
        **#{idx+1} {comp['player']}:**
        - RelX: {comp_relx:.2f} ft (Δ {comp_relx - selected_pitcher['AvgRelX']:+.2f})
        - RelZ: {comp_relz:.2f} ft (Δ {comp_relz - selected_pitcher['AvgRelZ']:+.2f})
        - Extension: {comp['Extension']:.2f} ft (Δ {comp['Extension'] - selected_pitcher['AvgExtension']:+.2f})
        - Arm Slot Distance: **{comp['Distance']:.2f} ft**
        """)

st.markdown("---")

# ---------- PITCH MIX COMPARISONS ----------
st.markdown("### 🎾 Pitch Mix Comparison")

# Calculate DSL pitch mix
dsl_pitch_mix = mlb_matching.calculate_pitch_mix(pitches, selected_pitcher['PitcherID'])

# Create tabs for each comp
comp_tabs = st.tabs([f"vs {comp['player']}" for _, comp in top_comps.iterrows()])

for tab_idx, (comp_idx, comp) in enumerate(top_comps.iterrows()):
    with comp_tabs[tab_idx]:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Parse MLB pitch mix
            mlb_pitch_mix = mlb_matching.parse_mlb_pitch_mix(comp)
            
            # Compare pitch mixes
            comparison_df = mlb_matching.compare_pitch_mixes(dsl_pitch_mix, mlb_pitch_mix)
            
            if not comparison_df.empty:
                # Create bar chart
                fig = go.Figure()
                
                fig.add_trace(go.Bar(
                    name=selected_pitcher_name,
                    x=comparison_df['PitchType'],
                    y=comparison_df['DSL%'],
                    marker_color='#CE1141',
                    text=comparison_df['DSL%'].round(1),
                    textposition='outside',
                    texttemplate='%{text}%'
                ))
                
                fig.add_trace(go.Bar(
                    name=comp['player'],
                    x=comparison_df['PitchType'],
                    y=comparison_df['MLB%'],
                    marker_color='#4299E1',
                    text=comparison_df['MLB%'].round(1),
                    textposition='outside',
                    texttemplate='%{text}%'
                ))
                
                fig.update_layout(
                    title=f"Pitch Mix: {selected_pitcher_name} vs {comp['player']}",
                    xaxis_title="Pitch Type",
                    yaxis_title="Usage %",
                    barmode='group',
                    height=400,
                    plot_bgcolor='#0A0F1E',
                    paper_bgcolor='#0A0F1E',
                    font=dict(color='#E6ECF2')
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Show data table
                st.markdown("**Detailed Comparison:**")
                comparison_display = comparison_df.copy()
                comparison_display['DSL%'] = comparison_display['DSL%'].round(1).astype(str) + '%'
                comparison_display['MLB%'] = comparison_display['MLB%'].round(1).astype(str) + '%'
                comparison_display['Difference'] = comparison_display['Difference'].round(1).astype(str) + '%'
                st.dataframe(comparison_display, use_container_width=True, hide_index=True)
            else:
                st.info("No pitch mix data available for comparison")
        
        with col2:
            st.markdown("**💡 Insights:**")
            insights = mlb_matching.get_comp_insights(dsl_pitch_mix, mlb_pitch_mix, comp['player'])
            for insight in insights:
                st.markdown(f"- {insight}")

st.markdown("---")

# ---------- COMPARISON TABLE ----------
st.markdown("### 📊 Detailed Comparison Table")

# Build comparison table
comp_table = []
for _, comp in top_comps.iterrows():
    comp_table.append({
        'Rank': f"#{idx+1}",
        'MLB Pitcher': comp['player'],
        'Similarity': f"{comp['SimilarityScore']:.1f}%",
        'Arm Slot Dist': f"{comp['Distance']:.2f} ft",
        'Ext Diff': f"{comp.get('ExtensionDiff', 0):.2f} ft",
        'Extension': f"{comp['Extension']:.2f} ft",
        'RelX': f"{comp['RelX']/12:.2f} ft",
        'RelZ': f"{comp['RelZ']/12:.2f} ft",
        'ΔExtension': f"{comp['Extension'] - selected_pitcher['AvgExtension']:+.2f}",
        'ΔRelX': f"{comp['RelX']/12 - selected_pitcher['AvgRelX']:+.2f}",
        'ΔRelZ': f"{comp['RelZ']/12 - selected_pitcher['AvgRelZ']:+.2f}"
    })

comp_df = pd.DataFrame(comp_table)
st.dataframe(comp_df, use_container_width=True, hide_index=True)

# ---------- METHODOLOGY ----------
with st.expander("ℹ️ How Matching Works"):
    st.markdown("""
    **Matching Algorithm (Updated):**
    - **PRIMARY:** Release point similarity (RelX, RelZ only)
      - Formula: `√[(RelX₁-RelX₂)² + (RelZ₁-RelZ₂)²]`
      - Focuses on arm slot and release height
    - **SECONDARY:** Extension difference (as tiebreaker)
      - Used to rank pitchers with similar arm slots
    - **Handedness:** Only matches same-handed pitchers (RHP→RHP, LHP→LHP)
    
    **Why This Approach:**
    - **Arm slot** (RelX, RelZ) defines pitching mechanics and movement profiles
    - **Extension** is more about how far they get down the mound
    - Pitchers with similar arm slots but different extensions can still have valuable comps
    - DSL pitchers typically have lower extension than MLB (5.75 ft vs 6.46 ft avg)
    
    **Release Characteristics:**
    - **RelX (Release Side):** Horizontal position at release from center of rubber (feet)
      - Negative = arm side for RHP, glove side for LHP
      - Positive = glove side for RHP, arm side for LHP
    - **RelZ (Release Height):** Vertical position at release above ground (feet)
    - **Extension:** Distance from rubber at release (feet)
    
    **Similarity Score:**
    - Based on arm slot distance (RelX, RelZ)
    - 100% = identical arm slot
    - Extension shown separately as "Ext Diff"
    
    **Interpretation:**
    - **Excellent (90%+):** Nearly identical arm slot
    - **Very Good (75-90%):** Very similar arm slot, minor differences
    - **Good (60-75%):** Similar arm slot
    - **Fair (<60%):** Some similarities in arm slot
    
    **Use Cases:**
    - Study MLB comp's pitch design from similar arm slot
    - Understand movement profiles from similar release angle
    - Set realistic targets for arm slot optimization
    - Learn sequencing strategies from similar deliveries
    """)

st.markdown("---")
st.caption("💡 **Tip:** Matching focuses on arm slot (RelX, RelZ) first, then considers extension. This finds pitchers with similar mechanics even if they have different stride lengths.")
