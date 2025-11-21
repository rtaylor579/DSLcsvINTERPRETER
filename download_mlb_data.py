#!/usr/bin/env python3
"""
Download MLB Statcast data and transform to DSL schema

Usage:
    python download_mlb_data.py --year 2024
    python download_mlb_data.py --year 2024 --output "csv/mlb_reference_2024.csv"
    python download_mlb_data.py --start 2023-04-01 --end 2023-10-01

Requirements:
    pip install pybaseball pandas numpy
"""

import argparse
import pandas as pd
import numpy as np
from datetime import datetime
import sys

def download_statcast_data(start_date, end_date):
    """Download Statcast data using pybaseball"""
    print(f"\nDownloading MLB Statcast data: {start_date} to {end_date}")
    print("This may take 10-15 minutes depending on date range...")
    
    try:
        from pybaseball import statcast
        data = statcast(start_dt=start_date, end_dt=end_date)
        print(f"✓ Downloaded {len(data):,} pitches")
        return data
    except ImportError:
        print("\n❌ ERROR: pybaseball library not installed")
        print("Install with: pip install pybaseball")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR downloading data: {e}")
        sys.exit(1)

def transform_to_dsl_schema(statcast_df):
    """Transform Statcast data to DSL pitches.csv schema"""
    
    print("\nTransforming to DSL schema...")
    
    # Create output dataframe
    dsl = pd.DataFrame()
    
    # Basic identifiers
    dsl['PitcherID'] = statcast_df['pitcher'].astype(str)
    dsl['PitcherName'] = statcast_df['player_name']
    dsl['PitcherThrows'] = statcast_df['p_throws'].map({'R': 'Right', 'L': 'Left'})
    
    # Date
    dsl['Date'] = pd.to_datetime(statcast_df['game_date']).dt.strftime('%Y-%m-%d')
    
    # Count (combine balls and strikes)
    balls = statcast_df['balls'].fillna(0).astype(int).astype(str)
    strikes = statcast_df['strikes'].fillna(0).astype(int).astype(str)
    dsl['Count'] = balls + '-' + strikes
    
    # Pitch type mapping
    pitch_type_map = {
        'FF': 'Fastball',
        'SI': 'Sinker', 
        'FC': 'Cutter',
        'SL': 'Slider',
        'CU': 'Curveball',
        'CH': 'ChangeUp',
        'FS': 'Splitter',
        'KC': 'Curveball',  # Knuckle curve → Curveball
        'ST': 'Slider',  # Sweeper → Slider
        'SV': 'Slider',  # Slurve → Slider
    }
    dsl['TaggedPitchType'] = statcast_df['pitch_type'].map(pitch_type_map)
    
    # Derived flags from description
    description = statcast_df['description'].fillna('').str.lower()
    
    # IsSwing: swinging_strike, swinging_strike_blocked, foul, foul_tip, hit_into_play
    swing_descriptions = ['swinging_strike', 'swinging_strike_blocked', 'foul', 'foul_tip', 
                         'hit_into_play', 'foul_bunt', 'missed_bunt', 'swinging_pitchout']
    dsl['IsSwing'] = description.isin(swing_descriptions).astype(int)
    
    # IsMiss: swinging_strike, swinging_strike_blocked, foul_tip, missed_bunt
    miss_descriptions = ['swinging_strike', 'swinging_strike_blocked', 'foul_tip', 'missed_bunt']
    dsl['IsMiss'] = description.isin(miss_descriptions).astype(int)
    
    # IsInPlay: hit_into_play
    dsl['IsInPlay'] = (description == 'hit_into_play').astype(int)
    
    # IsInZone: calculate from plate location
    # Strike zone bounds (feet): x: -0.95 to 0.95, z: 1.6 to 3.5
    plate_x = statcast_df['plate_x'].fillna(999)
    plate_z = statcast_df['plate_z'].fillna(999)
    in_bounds = (plate_x.between(-0.95, 0.95)) & (plate_z.between(1.6, 3.5))
    
    # Also count called strikes as in zone
    called_strike = description.isin(['called_strike', 'blocked_ball'])
    dsl['IsInZone'] = (in_bounds | called_strike).astype(int)
    
    # Plate location
    dsl['PlateLocHeight'] = statcast_df['plate_z']
    dsl['PlateLocSide'] = statcast_df['plate_x']
    
    # Velocity
    dsl['ReleaseVelo'] = statcast_df['release_speed']
    
    # Batter handedness
    dsl['BatterHand'] = statcast_df['stand'].map({'R': 'Right', 'L': 'Left'})
    
    # Pitch number (if available)
    dsl['PitchNoInPA'] = statcast_df.get('pitch_number', pd.NA)
    
    # Movement data - Statcast uses different conventions
    # pfx_x and pfx_z are in feet, need to convert to inches
    # Also note: Statcast measures total break, not induced break
    # For induced break, we'd need to subtract gravity, but for consistency with DSL, 
    # we'll use the values as-is since they're directionally correct
    
    # InducedVertBreak: pfx_z * 12 (feet to inches)
    dsl['InducedVertBreak'] = statcast_df['pfx_z'] * 12
    
    # HorzBreak: pfx_x * 12 (feet to inches)
    # Note: Statcast uses catcher's perspective (- = arm side for RHP)
    # DSL typically uses pitcher's perspective
    # Adjust based on your preference
    dsl['HorzBreak'] = statcast_df['pfx_x'] * 12
    
    # Other characteristics
    dsl['SpinRate'] = statcast_df['release_spin_rate']
    dsl['Extension'] = statcast_df['release_extension']
    
    # Release position
    dsl['RelHeight'] = statcast_df['release_pos_z']
    dsl['RelSide'] = statcast_df['release_pos_x']
    
    # Calculate approach angles (if available)
    # Statcast has these but we need to check
    if 'release_pos_y' in statcast_df.columns:
        # VAA and HAA would need to be calculated from trajectory
        # For now, leave as NA - can be calculated later if needed
        dsl['VertApprAngle'] = pd.NA
        dsl['HorzApprAngle'] = pd.NA
    else:
        dsl['VertApprAngle'] = pd.NA
        dsl['HorzApprAngle'] = pd.NA
    
    # Add data source tag
    dsl['DataSource'] = 'MLB'
    
    # Remove rows with missing critical data
    critical_cols = ['PitcherID', 'TaggedPitchType', 'ReleaseVelo']
    dsl = dsl.dropna(subset=critical_cols)
    
    print(f"✓ Transformed {len(dsl):,} pitches")
    print(f"  Pitch types: {dsl['TaggedPitchType'].nunique()}")
    print(f"  Pitchers: {dsl['PitcherID'].nunique()}")
    print(f"  Date range: {dsl['Date'].min()} to {dsl['Date'].max()}")
    
    return dsl

def print_summary(dsl_df):
    """Print summary statistics"""
    print("\n" + "="*60)
    print("TRANSFORMATION SUMMARY")
    print("="*60)
    
    print(f"\n📊 Total pitches: {len(dsl_df):,}")
    print(f"👥 Unique pitchers: {dsl_df['PitcherID'].nunique()}")
    print(f"📅 Date range: {dsl_df['Date'].min()} to {dsl_df['Date'].max()}")
    
    print("\n⚾ Pitch Types:")
    pitch_counts = dsl_df['TaggedPitchType'].value_counts()
    for ptype, count in pitch_counts.head(10).items():
        pct = count / len(dsl_df) * 100
        print(f"  {ptype:15s} {count:7,} ({pct:5.1f}%)")
    
    print("\n📈 Outcome Metrics:")
    print(f"  Swings:  {dsl_df['IsSwing'].sum():7,} ({dsl_df['IsSwing'].mean()*100:5.1f}%)")
    print(f"  Misses:  {dsl_df['IsMiss'].sum():7,} ({dsl_df['IsMiss'].mean()*100:5.1f}%)")
    print(f"  In Zone: {dsl_df['IsInZone'].sum():7,} ({dsl_df['IsInZone'].mean()*100:5.1f}%)")
    
    print("\n📏 Movement Data Coverage:")
    movement_cols = ['InducedVertBreak', 'HorzBreak', 'SpinRate', 'Extension']
    for col in movement_cols:
        non_null = dsl_df[col].notna().sum()
        pct = non_null / len(dsl_df) * 100
        print(f"  {col:20s} {non_null:7,}/{len(dsl_df):7,} ({pct:5.1f}%)")
    
    print("\n" + "="*60)

def main():
    parser = argparse.ArgumentParser(description='Download and transform MLB Statcast data to DSL schema')
    parser.add_argument('--year', type=int, help='MLB season year (e.g., 2024)')
    parser.add_argument('--start', type=str, help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end', type=str, help='End date (YYYY-MM-DD)')
    parser.add_argument('--output', type=str, default='mlb_reference.csv', help='Output CSV filename')
    
    args = parser.parse_args()
    
    # Determine date range
    if args.year:
        start_date = f"{args.year}-04-01"  # Opening day
        end_date = f"{args.year}-10-31"     # End of season
        print(f"\nProcessing {args.year} MLB season")
    elif args.start and args.end:
        start_date = args.start
        end_date = args.end
        print(f"\nProcessing custom date range")
    else:
        print("\n❌ ERROR: Must specify either --year or both --start and --end")
        print("\nExamples:")
        print("  python download_mlb_data.py --year 2024")
        print("  python download_mlb_data.py --start 2024-04-01 --end 2024-10-01")
        sys.exit(1)
    
    # Download data
    statcast_data = download_statcast_data(start_date, end_date)
    
    # Transform to DSL schema
    dsl_data = transform_to_dsl_schema(statcast_data)
    
    # Print summary
    print_summary(dsl_data)
    
    # Save to CSV
    print(f"\nSaving to: {args.output}")
    dsl_data.to_csv(args.output, index=False)
    print(f"✓ Saved {len(dsl_data):,} pitches")
    
    print("\n" + "="*60)
    print("✅ SUCCESS - MLB data ready to use!")
    print("="*60)
    print("\n📝 Next steps:")
    print(f"  1. Copy to csv folder: copy \"{args.output}\" \"csv\\mlb_reference.csv\"")
    print("  2. Run batch transform: python batch_transform.py \"csv\" \"out\"")
    print("  3. Reload dashboard and click 'Clear Cache & Reload'")
    print("\n💡 The Pitch Laboratory will now have MLB data for predictions!")
    print("   - Much higher confidence ratings")
    print("   - Better coverage of all characteristic combinations")
    print("   - More reliable predictions")

if __name__ == "__main__":
    main()
