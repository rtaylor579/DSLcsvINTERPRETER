#!/usr/bin/env python3
r"""
Batch TrackMan -> DSL Dashboard CSV transformer

Processes all TrackMan CSV files in a folder and combines them into a single dataset.

Usage:
    python batch_transform.py INPUT_FOLDER OUTPUT_DIR

Example:
    python batch_transform.py "C:\SmithMachine\csv" "C:\SmithMachine\out"

This will:
1. Find all CSV files in INPUT_FOLDER
2. Transform each using the trackman_to_dashboard logic
3. Combine all pitches into a single pitches.csv
4. Combine all roster entries into a single roster.csv (with deduplication)
"""
import os
import sys
import pandas as pd
import glob
from trackman_to_dashboard import (
    find_col, parse_date, to_batter_hand,
    ZONE_X_MIN, ZONE_X_MAX, ZONE_Z_MIN, ZONE_Z_MAX,
    SWING_SET, MISS_SET, INPLAY_SET, CALLED_STRIKE
)
import numpy as np

def process_single_trackman(csv_path):
    """Process a single TrackMan CSV and return pitches and roster dataframes."""
    print(f"  Processing: {os.path.basename(csv_path)}")
    
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"  ⚠️  Error reading {csv_path}: {e}")
        return pd.DataFrame(), pd.DataFrame()
    
    # Identify columns (same logic as trackman_to_dashboard.py)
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
    
    # Get plate location first (needed for both paths)
    plate_x = pd.to_numeric(df[col_plate_x], errors="coerce") if col_plate_x else pd.Series([np.nan]*len(df))
    plate_z = pd.to_numeric(df[col_plate_z], errors="coerce") if col_plate_z else pd.Series([np.nan]*len(df))
    
    # Derived flags from PitchCall
    # Check if flags already exist (e.g., from MLB data), if not calculate from PitchCall
    if "IsSwing" in df.columns and "IsMiss" in df.columns and "IsInPlay" in df.columns and "IsInZone" in df.columns:
        # Already have these flags (e.g., MLB data), just copy them
        out["IsSwing"]  = pd.to_numeric(df["IsSwing"], errors="coerce").fillna(0).astype(int)
        out["IsMiss"]   = pd.to_numeric(df["IsMiss"], errors="coerce").fillna(0).astype(int)
        out["IsInPlay"] = pd.to_numeric(df["IsInPlay"], errors="coerce").fillna(0).astype(int)
        out["IsInZone"] = pd.to_numeric(df["IsInZone"], errors="coerce").fillna(0).astype(int)
    else:
        # Calculate from PitchCall (TrackMan data)
        pitchcall = df[col_pitch_call].astype(str).str.strip().str.lower() if col_pitch_call else ""
        out["IsSwing"]  = pitchcall.isin(SWING_SET).astype(int) if isinstance(pitchcall, pd.Series) else 0
        out["IsMiss"]   = pitchcall.isin(MISS_SET).astype(int) if isinstance(pitchcall, pd.Series) else 0
        out["IsInPlay"] = pitchcall.isin(INPLAY_SET).astype(int) if isinstance(pitchcall, pd.Series) else 0
        
        # Zone logic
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
    
    # Preserve DataSource column if it exists (for MLB data)
    if "DataSource" in df.columns:
        out["DataSource"] = df["DataSource"]
    else:
        out["DataSource"] = "DSL"  # Default to DSL for TrackMan files
    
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
    
    print(f"    ✓ {len(out)} pitches, {len(roster)} players")
    return out, roster

def main():
    if len(sys.argv) < 3:
        print("Usage: python batch_transform.py INPUT_FOLDER OUTPUT_DIR", file=sys.stderr)
        print("\nExample: python batch_transform.py \"C:\\SmithMachine\\csv\" \"C:\\SmithMachine\\out\"")
        sys.exit(2)
    
    input_folder = sys.argv[1]
    output_dir = sys.argv[2]
    
    if not os.path.exists(input_folder):
        print(f"Error: Input folder '{input_folder}' does not exist", file=sys.stderr)
        sys.exit(1)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all CSV files in input folder
    csv_pattern = os.path.join(input_folder, "*.csv")
    csv_files = glob.glob(csv_pattern)
    
    if not csv_files:
        print(f"Error: No CSV files found in '{input_folder}'", file=sys.stderr)
        sys.exit(1)
    
    print(f"Found {len(csv_files)} CSV file(s) to process:")
    for f in csv_files:
        print(f"  - {os.path.basename(f)}")
    print()
    
    # Process all CSVs
    all_pitches = []
    all_rosters = []
    
    for csv_file in csv_files:
        pitches_df, roster_df = process_single_trackman(csv_file)
        if not pitches_df.empty:
            all_pitches.append(pitches_df)
        if not roster_df.empty:
            all_rosters.append(roster_df)
    
    if not all_pitches:
        print("\n❌ No data extracted from any CSV files")
        sys.exit(1)
    
    # Combine all pitches
    print("\nCombining data...")
    combined_pitches = pd.concat(all_pitches, ignore_index=True)
    
    # Combine and deduplicate rosters
    combined_roster = pd.concat(all_rosters, ignore_index=True)
    combined_roster = combined_roster.drop_duplicates(subset=["PlayerID"], keep="last")
    
    # Sort by Date if present
    try:
        combined_pitches = combined_pitches.sort_values(["PitcherID","Date","PitchNoInPA"], kind="mergesort")
    except Exception:
        pass
    
    # Save
    out_path = os.path.join(output_dir, "pitches.csv")
    roster_path = os.path.join(output_dir, "roster.csv")
    combined_pitches.to_csv(out_path, index=False)
    combined_roster.to_csv(roster_path, index=False)
    
    # Print summary
    total = len(combined_pitches)
    swings = int(combined_pitches["IsSwing"].sum())
    misses = int(combined_pitches["IsMiss"].sum())
    inzone = int(combined_pitches["IsInZone"].sum())
    
    print(f"\n{'='*60}")
    print(f"✅ SUCCESS - Combined Data Saved")
    print(f"{'='*60}")
    print(f"📊 {out_path}")
    print(f"   Total pitches: {total:,}")
    print(f"   Swings: {swings:,} ({swings/total*100:.1f}%)")
    print(f"   Misses: {misses:,} ({misses/swings*100:.1f}% of swings)" if swings > 0 else f"   Misses: {misses:,}")
    print(f"   In Zone: {inzone:,} ({inzone/total*100:.1f}%)")
    print()
    print(f"👥 {roster_path}")
    print(f"   Players: {len(combined_roster):,}")
    print()
    print("🎯 Next steps:")
    print("   1. Open the dashboard: streamlit run Home.py")
    print("   2. Click 'Clear Cache & Reload' on the Home page")
    print("   3. Navigate to any page to explore your data")

if __name__ == "__main__":
    main()
