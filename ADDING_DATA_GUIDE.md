# Guide: Adding More Data to SmithMachine

## Overview

SmithMachine uses a two-step data pipeline:
1. **Transform:** TrackMan CSV → `pitches.csv` + `roster.csv` (with movement data)
2. **Load:** Dashboard loads the transformed CSVs from `C:\SmithMachine\out`

## 📁 Folder Structure

```
C:\SmithMachine\
├── csv/                          # ← Put raw TrackMan CSVs here
│   ├── 20250809-DRBraves-1.csv
│   ├── 20250810-DRBraves-2.csv   # Add more here
│   └── 20250811-DRBraves-3.csv
├── out/                          # ← Transformed data (dashboard reads from here)
│   ├── pitches.csv               # Combined pitch data
│   ├── roster.csv                # Combined player roster
│   ├── goals.csv                 # Player goals
│   └── plans.csv                 # Development plans
└── dsl_pitching_dashboard/       # The Streamlit app
```

## 🚀 Method 1: Batch Process (Recommended for Multiple Files)

**Use the new `batch_transform.py` script to process all CSVs at once.**

### Step 1: Add TrackMan CSVs
```bash
# Copy your TrackMan CSV files to the csv folder
copy "path\to\your\trackman_export.csv" "C:\SmithMachine\csv\"
```

### Step 2: Run Batch Transform
```bash
cd C:\SmithMachine
python batch_transform.py "csv" "out"
```

This will:
- ✅ Find ALL CSV files in the `csv` folder
- ✅ Transform each one (extract pitches, roster, movement data)
- ✅ Combine them into single `pitches.csv` and `roster.csv`
- ✅ Deduplicate players in roster
- ✅ Sort by date and pitcher

### Step 3: Reload Dashboard
```bash
cd dsl_pitching_dashboard
streamlit run Home.py
```

On the Home page, click **"🔄 Clear Cache & Reload"**

### Example Output:
```
Found 3 CSV file(s) to process:
  - 20250809-DRBraves-1.csv
  - 20250810-DRBraves-2.csv
  - 20250811-DRBraves-3.csv

  Processing: 20250809-DRBraves-1.csv
    ✓ 333 pitches, 8 players
  Processing: 20250810-DRBraves-2.csv
    ✓ 412 pitches, 10 players
  Processing: 20250811-DRBraves-3.csv
    ✓ 298 pitches, 9 players

Combining data...

============================================================
✅ SUCCESS - Combined Data Saved
============================================================
📊 C:\SmithMachine\out\pitches.csv
   Total pitches: 1,043
   Swings: 245 (23.5%)
   Misses: 98 (40.0% of swings)
   In Zone: 487 (46.7%)

👥 C:\SmithMachine\out\roster.csv
   Players: 15
```

## 🔄 Method 2: Single File Processing

**Use the original script to process one file at a time.**

### Option A: Process and Replace
```bash
# Transforms one CSV and overwrites pitches.csv and roster.csv
python trackman_to_dashboard.py "csv\new_file.csv" "out"
```

⚠️ **Warning:** This replaces your existing data!

### Option B: Process and Manually Append
```bash
# Process to a temporary location
python trackman_to_dashboard.py "csv\new_file.csv" "temp"

# Then manually combine in Python/Excel
# Or use the batch script method
```

## 📥 Method 3: Direct Upload (For Web Deployment)

If you're running the dashboard online:

1. Navigate to **Home** page
2. Select **"Manual upload"** mode
3. Upload your transformed CSVs:
   - `pitches.csv`
   - `roster.csv`
   - `goals.csv` (optional)
   - `plans.csv` (optional)

⚠️ You still need to transform TrackMan CSVs first using the scripts.

## 🔧 Workflow Examples

### Scenario 1: Weekly Data Updates

**Every week you get new TrackMan exports:**

```bash
# 1. Copy new CSV to csv folder
copy "Downloads\week2_data.csv" "C:\SmithMachine\csv\"

# 2. Run batch transform (combines everything)
cd C:\SmithMachine
python batch_transform.py "csv" "out"

# 3. Reload dashboard
# Open browser → Home → Click "Clear Cache & Reload"
```

### Scenario 2: New Season Start

**Clear old data and start fresh:**

```bash
# 1. Archive old data
move "out\pitches.csv" "archive\2024_pitches.csv"
move "out\roster.csv" "archive\2024_roster.csv"

# 2. Clear csv folder or move to archive
move "csv\*.csv" "archive\csv_2024\"

# 3. Add new season data to csv folder
copy "new_season_data\*.csv" "csv\"

# 4. Run batch transform
python batch_transform.py "csv" "out"

# 5. Update goals and plans for new season
# Edit goals.csv and plans.csv in out folder

# 6. Reload dashboard
```

### Scenario 3: Combining Multiple Sources

**You have TrackMan data from different locations:**

```bash
# Put all TrackMan CSVs in csv folder
copy "Location_A\*.csv" "C:\SmithMachine\csv\"
copy "Location_B\*.csv" "C:\SmithMachine\csv\"
copy "Location_C\*.csv" "C:\SmithMachine\csv\"

# Batch process - they'll all be combined
python batch_transform.py "csv" "out"
```

## 📊 Data Management Tips

### Organizing TrackMan Files

**Recommended naming convention:**
```
csv/
├── 20250809_DRBraves_Home.csv
├── 20250810_DRBraves_Away.csv
├── 20250815_DRBraves_Home.csv
└── ...
```

Use: `YYYYMMDD_Team_Location.csv`

### Keeping Historical Data

**Option 1: Archive folders**
```
archive/
├── 2024_Q1/
│   ├── pitches.csv
│   └── roster.csv
├── 2024_Q2/
│   ├── pitches.csv
│   └── roster.csv
└── current/
    ├── pitches.csv
    └── roster.csv
```

**Option 2: Date-stamped files**
```
out/
├── pitches_20250101.csv
├── pitches_20250201.csv
└── pitches_current.csv  # This is what dashboard loads
```

### Filtering Data in Dashboard

You don't need separate files for different time periods - use dashboard filters:
- **Date range filter:** Select specific dates
- **Player filter:** Focus on individual pitchers
- **Pitch type filter:** Analyze specific pitch types

The batch processing automatically includes dates, so you can filter in the dashboard.

## 🎯 Best Practices

### ✅ DO:
- Keep raw TrackMan CSVs in the `csv` folder
- Run batch transform to combine everything
- Click "Clear Cache & Reload" after transforming
- Archive old data periodically
- Use descriptive filenames with dates

### ❌ DON'T:
- Manually edit `pitches.csv` or `roster.csv` (regenerate instead)
- Mix different data formats in csv folder
- Delete TrackMan CSVs after transforming (keep originals)
- Forget to clear cache after regenerating data

## 🔍 Verifying Data

After adding data, verify it loaded correctly:

### Check File Sizes
```powershell
Get-ChildItem "C:\SmithMachine\out\*.csv" | Select-Object Name, Length
```

### Check Row Counts
```powershell
$pitches = Import-Csv "C:\SmithMachine\out\pitches.csv"
Write-Host "Total pitches: $($pitches.Count)"
```

### Check in Dashboard
- Home page → "Quick Peek" shows row counts
- Pitch Movement page → Sidebar shows pitch count
- Leaderboards → Should show all players

## 🆘 Troubleshooting

### "FileNotFoundError" when running batch transform
**Fix:** Check that csv folder exists and has CSV files:
```bash
dir "C:\SmithMachine\csv\*.csv"
```

### Dashboard shows old data
**Fix:** Click "Clear Cache & Reload" on Home page

### Players appear multiple times
**Fix:** The batch script deduplicates by PlayerID (keeps most recent)

### Missing movement data
**Fix:** Ensure TrackMan CSVs have movement columns (InducedVertBreak, HorzBreak, etc.)

### Dates not showing correctly
**Fix:** TrackMan CSVs should have UTCDateTime or LocalDateTime column

## 📝 Quick Reference

| Task | Command |
|------|---------|
| Process all CSVs in folder | `python batch_transform.py "csv" "out"` |
| Process single CSV | `python trackman_to_dashboard.py "file.csv" "out"` |
| Clear dashboard cache | Click "Clear Cache & Reload" on Home page |
| Check data loaded | Home → "Quick Peek" section |
| View in dashboard | Navigate to Leaderboards or Pitch Movement |

## 🎓 Summary

**To add more data:**
1. **Drop** TrackMan CSVs into `C:\SmithMachine\csv\`
2. **Run** `python batch_transform.py "csv" "out"`
3. **Reload** dashboard with "Clear Cache & Reload" button
4. **Enjoy** your updated analytics!

That's it! The batch script handles all the heavy lifting. 🚀
