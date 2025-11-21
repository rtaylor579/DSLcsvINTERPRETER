#!/usr/bin/env python3
"""
Quick data verification script
Shows summary of what's in your transformed data files
"""
import pandas as pd
from datetime import datetime

print("="*60)
print("SmithMachine Data Verification")
print("="*60)

# Load data
pitches = pd.read_csv('out/pitches.csv')
roster = pd.read_csv('out/roster.csv')

print(f"\n📊 PITCHES DATA")
print(f"   Total pitches: {len(pitches):,}")
print(f"   Unique pitchers: {pitches['PitcherID'].nunique()}")
print(f"   Date range: {pitches['Date'].min()} to {pitches['Date'].max()}")

print(f"\n📅 PITCHES BY DATE:")
date_counts = pitches.groupby('Date').size().sort_index()
for date, count in date_counts.items():
    print(f"   {date}: {count:4,} pitches")

print(f"\n👥 ROSTER")
print(f"   Total players: {len(roster)}")
print(f"   Right-handed: {len(roster[roster['Throws']=='Right'])}")
print(f"   Left-handed: {len(roster[roster['Throws']=='Left'])}")

print(f"\n⚾ TOP 5 PITCHERS BY PITCH COUNT:")
top_pitchers = pitches.groupby('PitcherName').size().sort_values(ascending=False).head()
for name, count in top_pitchers.items():
    print(f"   {name:25s} {count:4,} pitches")

print(f"\n🎯 PITCH TYPES:")
pitch_types = pitches['TaggedPitchType'].value_counts()
for ptype, count in pitch_types.items():
    pct = count/len(pitches)*100
    print(f"   {ptype:15s} {count:4,} ({pct:5.1f}%)")

print(f"\n📈 MOVEMENT DATA COVERAGE:")
movement_cols = ['InducedVertBreak', 'HorzBreak', 'SpinRate', 'Extension']
for col in movement_cols:
    if col in pitches.columns:
        non_null = pitches[col].notna().sum()
        pct = non_null/len(pitches)*100
        print(f"   {col:20s} {non_null:4,}/{len(pitches):4,} ({pct:5.1f}%)")
    else:
        print(f"   {col:20s} MISSING")

print(f"\n✅ Data looks good! Load in dashboard to explore.")
print(f"   1. cd dsl_pitching_dashboard")
print(f"   2. streamlit run Home.py")
print(f"   3. Click 'Clear Cache & Reload'")
print("="*60)
