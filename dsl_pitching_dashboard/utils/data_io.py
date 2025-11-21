import os
import pandas as pd
import streamlit as st

REQUIRED_FILES = [
    "pitches.csv",    # pitch-level data (one row per pitch)
    "roster.csv",     # mapping: player id -> name, handedness, level, etc.
    "goals.csv",      # player goals definitions
    "plans.csv",      # plan definitions / tasks
]

@st.cache_data(show_spinner=False)
def load_csv(path: str, _mtime: float = None) -> pd.DataFrame:
    """Load CSV with cache busting based on file modification time.
    _mtime parameter (prefixed with _) is used for cache key but not passed to function."""
    if not os.path.exists(path):
        return pd.DataFrame()
    try:
        df = pd.read_csv(path)
        return df
    except Exception:
        try:
            return pd.read_csv(path, encoding="latin-1")
        except Exception:
            return pd.DataFrame()

@st.cache_data(show_spinner=False)
def read_data_folder(folder: str):
    data = {}
    for fname in REQUIRED_FILES:
        fpath = os.path.join(folder, fname)
        # Get file modification time for cache busting
        mtime = os.path.getmtime(fpath) if os.path.exists(fpath) else 0
        data[fname] = load_csv(fpath, _mtime=mtime)
    return data

def ensure_minimal_columns(df: pd.DataFrame, needed: list[str]) -> pd.DataFrame:
    # Add missing columns if absent so the app doesn't crash
    for c in needed:
        if c not in df.columns:
            df[c] = pd.NA
    return df

def expected_schemas():
    return {
        "pitches.csv": [
            "PitcherID","PitcherName","Date","Count","TaggedPitchType",
            "IsSwing","IsMiss","IsInPlay","IsInZone",
            "PlateLocHeight","PlateLocSide","ReleaseVelo","BatterHand","PitchNoInPA",
            "InducedVertBreak","HorzBreak","SpinRate","Extension",
            "VertApprAngle","HorzApprAngle","RelHeight","RelSide"
        ],
        "roster.csv": ["PlayerID","PlayerName","Throws","Team","Level","DOB"],
        "goals.csv": ["PlayerID","GoalID","Metric","TargetValue","StartDate","EndDate","Notes","Owner"],
        "plans.csv": ["PlayerID","PlanID","Focus","Drill","Frequency","Owner","Status","Notes"]
    }
