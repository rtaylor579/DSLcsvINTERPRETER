# SmithMachine Troubleshooting Guide

## "No pitch movement data available" Error

If you see this error on the Pitch Movement page, follow these steps:

### Step 1: Load Data on Home Page First
The dashboard requires data to be loaded into session state before viewing any pages.

1. Navigate to the **Home** page
2. The folder path should default to `C:\SmithMachine\out`
3. Click **"Load from folder"** button
4. Wait for the success message
5. Then navigate to the Pitch Movement page

### Step 2: Check Debug Information
The Pitch Movement page now shows debug information when there's no data:

- Click the "🔍 Debug Information" expander to see:
  - How many pitches started
  - How many after each filter
  - What filters are active
  - Selected player and pitch types
  - Date range

### Step 3: Adjust Filters
Common filter issues:

**No pitch types selected:**
- The multiselect might be empty on first load
- Manually select pitch types (Fastball, ChangeUp, etc.)

**Date range issues:**
- If dates are showing as NaT or empty, manually select dates
- Make sure d1 (start) comes before d2 (end)

**Player filter:**
- Try "All Players" first to ensure data shows
- Then filter by specific player if needed

### Step 4: Verify Data Files
Check that your CSV files have movement data:

```bash
# Windows PowerShell
$csv = Import-Csv "C:\SmithMachine\out\pitches.csv"
$csv[0] | Select-Object PitcherName, InducedVertBreak, HorzBreak
```

Expected output should show numeric values, not empty fields.

### Step 5: Regenerate Data
If movement columns are missing or empty:

```bash
python C:\SmithMachine\trackman_to_dashboard.py "C:\SmithMachine\csv\20250809-DRBraves-1_unverified.csv" "C:\SmithMachine\out"
```

This will regenerate `pitches.csv` with all movement fields.

### Step 6: Check Column Names
The Pitch Movement page expects these columns:
- `InducedVertBreak`
- `HorzBreak`
- `TaggedPitchType`
- `ReleaseVelo`
- `SpinRate`
- `Extension`
- `VertApprAngle`
- `HorzApprAngle`
- `RelHeight`
- `RelSide`

If any are missing, the page will show an error.

## Common Issues

### Issue: "No pitches.csv loaded yet"
**Solution:** Go to Home page and load data first

### Issue: Movement columns missing
**Solution:** Regenerate pitches.csv with the transformer script

### Issue: All data filtered out
**Solution:** 
- Check pitch type filter - make sure types are selected
- Check date range - ensure it covers your data
- Try "All Players" instead of specific player

### Issue: Streamlit shows cached data
**Solution:** 
- Press 'C' in the browser to clear cache
- Or add `?clear_cache=true` to the URL
- Or restart the Streamlit server

## Verification Steps

### 1. Verify CSV Structure
```python
import pandas as pd
df = pd.read_csv('C:/SmithMachine/out/pitches.csv')
print(df.columns.tolist())
print(df[['InducedVertBreak', 'HorzBreak']].describe())
```

### 2. Check Data Loading
Look at the sidebar on Pitch Movement page:
- Should show "✓ Loaded X pitches"
- Should show "📊 X pitches with movement data"

### 3. Test Filters
1. Start with "All Players" and all pitch types selected
2. Make sure date range covers your data (shown in sidebar)
3. Gradually add filters to narrow down

## Getting Help

If problems persist:
1. Check the debug information in the expander
2. Verify `pitches.csv` has movement data columns
3. Ensure data was loaded on Home page first
4. Try clearing browser cache and reloading
5. Check console for Python errors

## Quick Fix Checklist

- [ ] Loaded data on Home page?
- [ ] At least one pitch type selected?
- [ ] Date range valid and covers data?
- [ ] pitches.csv has InducedVertBreak and HorzBreak columns?
- [ ] Movement data columns have numeric values (not empty)?
- [ ] Browser cache cleared if seeing old data?
