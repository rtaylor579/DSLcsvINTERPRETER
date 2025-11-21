# DSL Pitching Dashboard (Streamlit)

**No database required.** Point the app at a folder of CSVs or upload them directly.

## Run locally
```bash
pip install streamlit pandas plotly
cd dsl_pitching_dashboard
streamlit run Home.py
```

## Expected CSVs
- `pitches.csv`: one row per pitch (PitcherID, PitcherName, Date, Count, TaggedPitchType, IsSwing, IsMiss, IsInPlay, IsInZone, PlateLocHeight, PlateLocSide, ReleaseVelo, BatterHand, PitchNoInPA, InducedVertBreak, HorzBreak, SpinRate, Extension, VertApprAngle, HorzApprAngle, RelHeight, RelSide)
- `roster.csv`: PlayerID, PlayerName, Throws, Team, Level, DOB
- `goals.csv`: PlayerID, GoalID, Metric, TargetValue, StartDate, EndDate, Notes, Owner
- `plans.csv`: PlayerID, PlanID, Focus, Drill, Frequency, Owner, Status, Notes

## Pages
- **Leaderboards**: Slice by pitch type, count, batter hand, date, and rank by Swing% / Miss% / SwStr% / Zone% / Velocity / Movement metrics.
- **Plan Management**: Edit goals & plans in-place and export updated CSVs.
- **Player Pages**: Trend lines and current status vs goals.
- **Pitch Movement**: Visualize pitch movement profiles, release points, approach angles, and characteristics by pitch type.

## Pitch Movement Features
The dashboard now includes comprehensive pitch movement analysis:
- **Movement Profile**: IVB vs Horizontal Break scatter plot by pitch type
- **Release Point Analysis**: Visualization of release height and side position
- **Approach Angles**: VAA and HAA distributions by pitch type
- **Summary Statistics**: Average velocity, IVB, horizontal break, spin rate, and extension
- **Characteristics Table**: Detailed metrics grouped by pitch type

The theme is Braves-inspired and the UI is built to be minimal, fast, and clean.
