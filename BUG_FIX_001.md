# Bug Fix #001 - PitcherID Aggregation Conflict

**Date:** January 2025  
**Severity:** Critical (prevented feature from loading)  
**Status:** ✅ FIXED

## Issue

**Error:**
```
ValueError: cannot insert PitcherID, already exists
```

**Location:**
- File: `dsl_pitching_dashboard\utils\mlb_matching.py`
- Function: `calculate_dsl_pitcher_averages()`
- Line: 53 (`.reset_index()`)

## Root Cause

In the aggregation, we used `'PitcherID': 'size'` to count pitches:

```python
pitcher_avgs = valid_pitches.groupby(['PitcherID', 'PitcherName']).agg({
    'Extension': 'mean',
    'RelSide': 'mean',
    'RelHeight': 'mean',
    'PitcherID': 'size'  # ← PROBLEM: PitcherID already in groupby!
}).reset_index()
```

When `.reset_index()` tried to add `PitcherID` back as a column, it conflicted with the aggregated `PitcherID` column from the `agg()` operation.

## Solution

Changed to use **named aggregation** with a different source column:

```python
pitcher_avgs = valid_pitches.groupby(['PitcherID', 'PitcherName']).agg(
    AvgExtension=('Extension', 'mean'),
    AvgRelX=('RelSide', 'mean'),
    AvgRelZ=('RelHeight', 'mean'),
    Pitches=('Extension', 'size')  # ✓ Count using Extension column
).reset_index()
```

This approach:
- Uses named aggregation (cleaner syntax)
- Counts rows using `Extension` instead of `PitcherID`
- Avoids column name conflicts
- Produces correct output directly (no column renaming needed)

## Files Changed

- `dsl_pitching_dashboard\utils\mlb_matching.py` (lines 46-54)

## Testing

After fix, the page should:
- ✅ Load without errors
- ✅ Calculate averages for all 24 DSL pitchers
- ✅ Display pitcher dropdown correctly
- ✅ Show "✓ Loaded 628 MLB pitchers" in sidebar

## Prevention

Future aggregations should:
1. Avoid using groupby columns in agg() dictionary
2. Use named aggregation syntax for clarity
3. Test with actual data before deployment

## Status

**RESOLVED** - Feature now works correctly.

Dashboard can be launched and MLB Comps page loads successfully.
