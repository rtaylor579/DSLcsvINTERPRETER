import pandas as pd
import streamlit as st
from utils.ui import app_header, pill
from utils.i18n import t, language_selector
from utils import data_io

st.set_page_config(page_title="Player Pages • DSL Pitching", page_icon="👤", layout="wide")
app_header()
language_selector()
st.subheader(t("player.title"))

data_store = st.session_state.get("data_store", {})
pitches = data_store.get("pitches.csv", pd.DataFrame())
goals = data_store.get("goals.csv", pd.DataFrame())
roster = data_store.get("roster.csv", pd.DataFrame())

schemas = data_io.expected_schemas()
pitches = data_io.ensure_minimal_columns(pitches, schemas["pitches.csv"])
goals   = data_io.ensure_minimal_columns(goals,   schemas["goals.csv"])
roster  = data_io.ensure_minimal_columns(roster,  schemas["roster.csv"])

if roster.empty:
    st.warning(t("player.no_roster"))
    st.stop()

# Filter to DSL players only (exclude MLB reference data)
if 'DataSource' in pitches.columns:
    dsl_player_ids = pitches[pitches['DataSource'] == 'DSL']['PitcherID'].unique()
    roster = roster[roster['PlayerID'].isin(dsl_player_ids)].copy()

player_map = dict(zip(roster["PlayerName"].fillna("Unknown"), roster["PlayerID"]))
sel_player_name = st.selectbox(t("player.select"), sorted(player_map.keys()))
sel_player_id = player_map.get(sel_player_name)

player_pitches = pitches[pitches["PitcherID"] == sel_player_id].copy()
player_goals   = goals[goals["PlayerID"] == sel_player_id].copy()

if player_pitches.empty:
    st.info("No pitch data for this player.")
else:
    # Compute summary
    player_pitches["Date"] = pd.to_datetime(player_pitches["Date"], errors="coerce")
    g = player_pitches.groupby(player_pitches["Date"].dt.date).agg(
        Pitches=("PitcherID","size"),
        Swings=("IsSwing","sum"),
        Misses=("IsMiss","sum"),
        InZone=("IsInZone","sum")
    ).reset_index(names="Date")
    g["Swing%"] = (g["Swings"]/g["Pitches"]).round(3)
    g["Miss%"]  = (g["Misses"]/g["Swings"]).fillna(0).round(3)
    g["SwStr%"] = (g["Misses"]/g["Pitches"]).round(3)
    g["Zone%"]  = (g["InZone"]/g["Pitches"]).round(3)

    col1, col2, col3, col4 = st.columns(4)
    latest = g.tail(1).iloc[0] if len(g)>0 else None
    with col1: pill("Recent Swing%", f"{latest['Swing%'] if latest is not None else '—'}")
    with col2: pill("Recent Miss%", f"{latest['Miss%'] if latest is not None else '—'}")
    with col3: pill("Recent SwStr%", f"{latest['SwStr%'] if latest is not None else '—'}")
    with col4: pill("Recent Zone%", f"{latest['Zone%'] if latest is not None else '—'}")

    st.markdown("#### " + t("player.daily_trend"))
    st.line_chart(g.set_index("Date")[["Swing%","Miss%","SwStr%","Zone%"]])

st.markdown("---")
st.markdown("#### Player Goals & Performance")

# Define available metrics
available_metrics = {
    "First Pitch Strike %": {
        "calc": lambda df: (df[df['PitchNoInPA'] == 1]['IsInZone'].sum() / len(df[df['PitchNoInPA'] == 1]) * 100) if len(df[df['PitchNoInPA'] == 1]) > 0 else 0,
        "format": "{:.1f}%",
        "higher_better": True
    },
    "Swing & Miss %": {
        "calc": lambda df: (df['IsMiss'].sum() / df['IsSwing'].sum() * 100) if df['IsSwing'].sum() > 0 else 0,
        "format": "{:.1f}%",
        "higher_better": True
    },
    "Whiff %": {
        "calc": lambda df: (df['IsMiss'].sum() / len(df) * 100),
        "format": "{:.1f}%",
        "higher_better": True
    },
    "Zone %": {
        "calc": lambda df: (df['IsInZone'].sum() / len(df) * 100),
        "format": "{:.1f}%",
        "higher_better": True
    },
    "Chase Rate %": {
        "calc": lambda df: (df[(df['IsInZone'] == 0) & (df['IsSwing'] == 1)].shape[0] / df[df['IsInZone'] == 0].shape[0] * 100) if len(df[df['IsInZone'] == 0]) > 0 else 0,
        "format": "{:.1f}%",
        "higher_better": True
    },
    "Avg Velocity": {
        "calc": lambda df: df['ReleaseVelo'].mean(),
        "format": "{:.1f} mph",
        "higher_better": True
    },
    "Avg IVB": {
        "calc": lambda df: df['InducedVertBreak'].mean(),
        "format": "{:.1f}\"",
        "higher_better": True
    },
    "Avg Spin Rate": {
        "calc": lambda df: df['SpinRate'].mean(),
        "format": "{:.0f} rpm",
        "higher_better": True
    }
}

# Add new goal section
st.markdown("##### Add New Goal")
col_a, col_b, col_c = st.columns([2, 1, 1])

with col_a:
    goal_metric = st.selectbox("Metric", list(available_metrics.keys()), key="new_goal_metric")

with col_b:
    goal_target = st.number_input("Target Value", min_value=0.0, max_value=200.0, value=65.0, step=0.5, key="new_goal_target")

with col_c:
    st.write("")  # Spacing
    st.write("")  # Spacing
    if st.button("Add Goal", type="primary"):
        # Add goal to goals dataframe
        new_goal = pd.DataFrame({
            "PlayerID": [sel_player_id],
            "PlayerName": [sel_player_name],
            "Metric": [goal_metric],
            "Target": [goal_target],
            "DateSet": [pd.Timestamp.now().strftime("%Y-%m-%d")]
        })
        
        # Update goals in session state
        if "goals.csv" not in st.session_state.get("data_store", {}):
            st.session_state["data_store"]["goals.csv"] = new_goal
        else:
            st.session_state["data_store"]["goals.csv"] = pd.concat([
                st.session_state["data_store"]["goals.csv"], 
                new_goal
            ], ignore_index=True)
        
        st.success(f"Added goal: {goal_metric} ≥ {goal_target}")
        st.rerun()

# Display existing goals with grades
st.markdown("##### Current Goals & Performance")

# Reload goals after potential update
player_goals = st.session_state.get("data_store", {}).get("goals.csv", pd.DataFrame())
if not player_goals.empty:
    player_goals = player_goals[player_goals["PlayerID"] == sel_player_id].copy()

if player_goals.empty:
    st.info("No goals set yet. Add a goal above to track performance.")
else:
    # Calculate current performance and grade for each goal
    results = []
    
    for idx, goal_row in player_goals.iterrows():
        metric_name = goal_row["Metric"]
        target_value = goal_row["Target"]
        
        if metric_name in available_metrics:
            metric_info = available_metrics[metric_name]
            
            # Calculate current value
            try:
                current_value = metric_info["calc"](player_pitches)
            except:
                current_value = 0
            
            # Calculate grade
            if metric_info["higher_better"]:
                percentage = (current_value / target_value * 100) if target_value > 0 else 0
            else:
                percentage = (target_value / current_value * 100) if current_value > 0 else 0
            
            # Assign letter grade
            if percentage >= 100:
                grade = "A+"
                grade_color = "🟢"
            elif percentage >= 90:
                grade = "A"
                grade_color = "🟢"
            elif percentage >= 80:
                grade = "B"
                grade_color = "🟡"
            elif percentage >= 70:
                grade = "C"
                grade_color = "🟠"
            elif percentage >= 60:
                grade = "D"
                grade_color = "🔴"
            else:
                grade = "F"
                grade_color = "🔴"
            
            results.append({
                "Goal": metric_name,
                "Target": metric_info["format"].format(target_value),
                "Current": metric_info["format"].format(current_value),
                "Progress": f"{percentage:.0f}%",
                "Grade": f"{grade_color} {grade}",
                "Date Set": goal_row.get("DateSet", "—")
            })
    
    if results:
        results_df = pd.DataFrame(results)
        st.dataframe(results_df, use_container_width=True, height=300)
        
        # Add delete functionality
        st.markdown("##### Manage Goals")
        goal_to_delete = st.selectbox("Select goal to delete", 
                                      [""] + [r["Goal"] for r in results],
                                      key="delete_goal_select")
        
        col_del1, col_del2 = st.columns([1, 4])
        with col_del1:
            if goal_to_delete and st.button("Delete Goal", type="secondary"):
                # Remove goal from dataframe
                updated_goals = st.session_state["data_store"]["goals.csv"]
                mask = ~((updated_goals["PlayerID"] == sel_player_id) & 
                        (updated_goals["Metric"] == goal_to_delete))
                st.session_state["data_store"]["goals.csv"] = updated_goals[mask].copy()
                st.success(f"Deleted goal: {goal_to_delete}")
                st.rerun()
