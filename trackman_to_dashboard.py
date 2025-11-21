#!/usr/bin/env python3
"""
TrackMan -> DSL Dashboard CSV transformer

Usage:
    python trackman_to_dashboard.py INPUT_TRACKMAN.csv OUTPUT_DIR

Outputs:
    - OUTPUT_DIR/pitches.csv
    - OUTPUT_DIR/roster.csv

Expected TrackMan fields (case-insensitive; flexible naming handled):
    PitcherId, Pitcher, PitcherThrows
    BatterSide
    TaggedPitchType
    PitchCall (e.g., StrikeSwinging, StrikeCalled, InPlay, FoulBall, BallCalled)
    PlateLocHeight, PlateLocSide
    RelSpeed (mph)
    PitchofPA
    Count (e.g., "0-1")
    UTCDateTime or LocalDateTime
    
    Pitch Movement/Characteristics:
    InducedVertBreak, HorzBreak, SpinRate, Extension
    VertApprAngle, HorzApprAngle, RelHeight, RelSide

Derived flags:
    IsSwing   = 1 if PitchCall in {StrikeSwinging, FoulBall, InPlay} else 0
    IsMiss    = 1 if PitchCall == StrikeSwinging else 0
    IsInPlay  = 1 if PitchCall == InPlay else 0
    IsInZone  = 1 if (PlateLocSide, PlateLocHeight) are within zone bounds OR PitchCall == StrikeCalled

Zone bounds (approximate; feet):
    HORIZONTAL: [-0.95, 0.95]
    VERTICAL:   [1.60, 3.50]

You can tweak bounds via environment variables:
    ZONE_X_MIN, ZONE_X_MAX, ZONE_Z_MIN, ZONE_Z_MAX
"""
import os
import sys
import pandas as pd
import numpy as np

ZONE_X_MIN = float(os.getenv("ZONE_X_MIN", "-0.95"))
ZONE_X_MAX = float(os.getenv("ZONE_X_MAX", "0.95"))
ZONE_Z_MIN = float(os.getenv("ZONE_Z_MIN", "1.60"))
ZONE_Z_MAX = float(os.getenv("ZONE_Z_MAX", "3.50"))

SWING_SET = {"strikeswinging", "foulball", "inplay"}
MISS_SET = {"strikeswinging"}
INPLAY_SET = {"inplay"}
CALLED_STRIKE = "strikecalled"

def find_col(df, candidates):
    cols = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in cols:
            return cols[cand.lower()]
    return None

def parse_date(df):
    dt_col = find_col(df, ["UTCDateTime", "LocalDateTime", "DateTime", "GameDateTime"])
    if dt_col is None:
        return pd.Series([pd.NaT] * len(df))
    dt = pd.to_datetime(df[dt_col], errors="coerce", utc=True)
    return dt.dt.tz_convert("UTC").dt.date if hasattr(dt.dt, "tz_convert") else dt.dt.date

def to_batter_hand(val):
    if pd.isna(val): return pd.NA
    s = str(val).strip().lower()
    if s.startswith("r"): return "R"
    if s.startswith("l"): return "L"
    return pd.NA

def main():
    if len(sys.argv) < 3:
        print("Usage: python trackman_to_dashboard.py INPUT_TRACKMAN.csv OUTPUT_DIR", file=sys.stderr)
        sys.exit(2)
    inp = sys.argv[1]
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)

    df = pd.read_csv(inp)

    # Identify columns
    col_pitcher_id   = find_col(df, ["PitcherId","PitcherID","Pitcher_ID"])
    col_pitcher_name = find_col(df, ["Pitcher","PitcherName"])
    col_throws       = find_col(df, ["PitcherThrows","Throws"])
    col_batter_side  = find_col(df, ["BatterSide","BatterHand","HitterSide"])
    col_pitch_type   = find_col(df, ["TaggedPitchType","PitchType","AutoPitchType"])
    col_pitch_call   = find_col(df, ["PitchCall","Call","ResultPitchCall"])
    col_plate_z      = find_col(df, ["PlateLocHeight","PlateZ","PlateHeight"])
    col_plate_x      = find_col(df, ["PlateLocSide","PlateX","PlateSide"])
    col_velo         = find_col(df, ["RelSpeed","ReleaseVelo","ReleaseVelocity","StartSpeed"])
    col_pitch_of_pa  = find_col(df, ["PitchofPA","PitchOfPA","PitchNoInPA","PitchNumberInPA"])
    col_count        = find_col(df, ["Count","BallStrikeCount","BallsStrikes"])
    
    # Pitch movement/characteristics columns
    col_ivb          = find_col(df, ["InducedVertBreak","IVB","InducedVB"])
    col_hb           = find_col(df, ["HorzBreak","HB","HorizontalBreak"])
    col_spin_rate    = find_col(df, ["SpinRate","Spin"])
    col_extension    = find_col(df, ["Extension","Ext"])
    col_vaa          = find_col(df, ["VertApprAngle","VAA","VerticalApproachAngle"])
    col_haa          = find_col(df, ["HorzApprAngle","HAA","HorizontalApproachAngle"])
    col_rel_height   = find_col(df, ["RelHeight","ReleaseHeight","RelZ"])
    col_rel_side     = find_col(df, ["RelSide","ReleaseSide","RelX"])

    # Build output dataframe
    out = pd.DataFrame()
    out["PitcherID"]    = df[col_pitcher_id] if col_pitcher_id else pd.NA
    out["PitcherName"]  = df[col_pitcher_name] if col_pitcher_name else pd.NA
    out["PitcherThrows"] = df[col_throws] if col_throws else pd.NA  # ADD: Pitcher handedness
    out["Date"]         = parse_date(df)
    out["Count"]        = df[col_count] if col_count else pd.NA
    out["TaggedPitchType"] = df[col_pitch_type] if col_pitch_type else pd.NA

    # Derived flags from PitchCall
    pitchcall = df[col_pitch_call].astype(str).str.strip().str.lower() if col_pitch_call else ""
    out["IsSwing"]  = pitchcall.isin(SWING_SET).astype(int) if isinstance(pitchcall, pd.Series) else 0
    out["IsMiss"]   = pitchcall.isin(MISS_SET).astype(int) if isinstance(pitchcall, pd.Series) else 0
    out["IsInPlay"] = pitchcall.isin(INPLAY_SET).astype(int) if isinstance(pitchcall, pd.Series) else 0

    # Zone logic: called strike is always zone; else use plate loc bounds
    plate_x = pd.to_numeric(df[col_plate_x], errors="coerce") if col_plate_x else pd.Series([np.nan]*len(df))
    plate_z = pd.to_numeric(df[col_plate_z], errors="coerce") if col_plate_z else pd.Series([np.nan]*len(df))
    in_bounds = (plate_x.between(ZONE_X_MIN, ZONE_X_MAX)) & (plate_z.between(ZONE_Z_MIN, ZONE_Z_MAX))
    called_strike_mask = pitchcall.eq(CALLED_STRIKE) if isinstance(pitchcall, pd.Series) else False
    out["IsInZone"] = ((in_bounds) | (called_strike_mask)).astype(int)

    out["PlateLocHeight"] = plate_z
    out["PlateLocSide"]   = plate_x
    out["ReleaseVelo"]    = pd.to_numeric(df[col_velo], errors="coerce") if col_velo else pd.NA
    out["BatterHand"]     = (df[col_batter_side].apply(to_batter_hand) if col_batter_side else pd.NA)
    out["PitchNoInPA"]    = pd.to_numeric(df[col_pitch_of_pa], errors="coerce") if col_pitch_of_pa else pd.NA
    
    # Pitch movement/characteristics
    out["InducedVertBreak"] = pd.to_numeric(df[col_ivb], errors="coerce") if col_ivb else pd.NA
    out["HorzBreak"]        = pd.to_numeric(df[col_hb], errors="coerce") if col_hb else pd.NA
    out["SpinRate"]         = pd.to_numeric(df[col_spin_rate], errors="coerce") if col_spin_rate else pd.NA
    out["Extension"]        = pd.to_numeric(df[col_extension], errors="coerce") if col_extension else pd.NA
    out["VertApprAngle"]    = pd.to_numeric(df[col_vaa], errors="coerce") if col_vaa else pd.NA
    out["HorzApprAngle"]    = pd.to_numeric(df[col_haa], errors="coerce") if col_haa else pd.NA
    out["RelHeight"]        = pd.to_numeric(df[col_rel_height], errors="coerce") if col_rel_height else pd.NA
    out["RelSide"]          = pd.to_numeric(df[col_rel_side], errors="coerce") if col_rel_side else pd.NA

    # Roster
    roster_cols = ["PlayerID","PlayerName","Throws","Team","Level","DOB"]
    roster = pd.DataFrame(columns=roster_cols)
    if col_pitcher_id or col_pitcher_name:
        temp = pd.DataFrame({
            "PlayerID":   df[col_pitcher_id] if col_pitcher_id else pd.NA,
            "PlayerName": df[col_pitcher_name] if col_pitcher_name else pd.NA,
            "Throws":     df[col_throws] if col_throws else pd.NA,
        })
        roster = temp.drop_duplicates().copy()
        for extra in ["Team","Level","DOB"]:
            if extra not in roster.columns:
                roster[extra] = pd.NA
        roster = roster[roster_cols]

    # Sort by Date if present
    try:
        out = out.sort_values(["PitcherID","Date","PitchNoInPA"], kind="mergesort")
    except Exception:
        pass

    # Save
    out_path = os.path.join(outdir, "pitches.csv")
    roster_path = os.path.join(outdir, "roster.csv")
    out.to_csv(out_path, index=False)
    roster.to_csv(roster_path, index=False)

    # Print a tiny report
    total = len(out)
    swings = int(out["IsSwing"].sum())
    misses = int(out["IsMiss"].sum())
    inzone = int(out["IsInZone"].sum())
    print(f"Saved {out_path} ({total} rows). Swings={swings}, Misses={misses}, InZone={inzone}")
    print(f"Saved {roster_path} ({len(roster)} players).")

if __name__ == "__main__":
    main()
