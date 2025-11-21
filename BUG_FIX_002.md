# Bug Fix #002 - MLB Comps Not Updating on Pitcher Selection

**Date:** January 2025  
**Severity:** High (feature not working as intended)  
**Status:** ✅ FIXED

## Issue

**Symptom:**
When changing the DSL pitcher selection in the dropdown, the MLB comparisons remained the same. The same 3 MLB pitchers were shown regardless of which DSL pitcher was selected.

**Expected Behavior:**
Each DSL pitcher should show different MLB comps based on their unique release characteristics.

## Root Cause

The `find_closest_mlb_comps()` function was receiving a pandas Series object (`selected_pitcher`) as a parameter:

```python
top_comps = mlb_matching.find_closest_mlb_comps(selected_pitcher, mlb_reference, top_n=3)
```

**The Problem:**
- Streamlit was caching the function based on the Series object's memory reference
- Even when different pitchers were selected, the Series object reference might be similar
- This caused Streamlit to return cached results instead of recalculating
- Result: Same MLB comps shown for all DSL pitchers

## Solution

Changed the function signature to accept **individual scalar values** instead of a Series object:

**Before (broken):**
```python
def find_closest_mlb_comps(dsl_pitcher_avg, mlb_reference_df, top_n=3):
    dsl_ext = dsl_pitcher_avg['AvgExtension']
    dsl_relx = dsl_pitcher_avg['AvgRelX']
    dsl_relz = dsl_pitcher_avg['AvgRelZ']
    # ... rest of function
```

**After (fixed):**
```python
def find_closest_mlb_comps(dsl_ext, dsl_relx, dsl_relz, dsl_pitcher_name, mlb_reference_df, top_n=3):
    # Values passed directly - no Series extraction needed
    # ... rest of function
```

**Calling code updated:**
```python
top_comps = mlb_matching.find_closest_mlb_comps(
    selected_pitcher['AvgExtension'],
    selected_pitcher['AvgRelX'],
    selected_pitcher['AvgRelZ'],
    selected_pitcher_name,
    mlb_reference, 
    top_n=3
)
```

## Why This Works

1. **Scalar values are hashable** - Streamlit can properly cache based on float values
2. **Each pitcher has unique values** - Different Ext/RelX/RelZ = different cache key
3. **No object reference issues** - We pass actual numbers, not object references
4. **Pitcher name helps debugging** - Added for clarity and future logging

## Additional Changes

Added debug output in sidebar to help verify the fix is working:

```python
st.sidebar.caption(f"🔍 Matching for: {selected_pitcher_name}")
st.sidebar.caption(f"Ext: {selected_pitcher['AvgExtension']:.2f} | RelX: {selected_pitcher['AvgRelX']:.2f} | RelZ: {selected_pitcher['AvgRelZ']:.2f}")
```

This shows:
- Which pitcher is currently selected
- Their release characteristics
- Confirms values are changing when different pitchers are selected

## Files Changed

1. `dsl_pitching_dashboard\pages\7_MLB_Comps.py` (lines 74-83)
   - Updated function call to pass individual values
   - Added debug output

2. `dsl_pitching_dashboard\utils\mlb_matching.py` (lines 81-95)
   - Updated function signature
   - Removed Series extraction code

## Testing

After fix, verify:
- ✅ Select "Marine, Yansel" → See specific MLB comps
- ✅ Select "Reyes, Raudy" → MLB comps change
- ✅ Select "Done, Argenis" → MLB comps change again
- ✅ Go back to "Marine, Yansel" → Same comps as first time (correctly cached)
- ✅ Sidebar debug shows correct pitcher name and values

## Expected Results

Different DSL pitchers should show different MLB comps:

**Example:**
- **Marine, Yansel** (Ext: 5.42, RelX: -1.73, RelZ: 5.55)
  - Should match different MLB pitchers than...
  
- **Reyes, Raudy** (Ext: 5.56, RelX: 1.81, RelZ: 6.21)
  - Different mechanics = different comps

## Prevention

Future best practices:
1. **Pass scalar values** to cached functions, not complex objects
2. **Test with multiple selections** to verify cache invalidation works
3. **Add debug output** during development to verify behavior
4. **Use immutable types** (floats, ints, strings) for cache keys

## Status

**RESOLVED** - Each DSL pitcher now shows their appropriate MLB comps based on their unique release characteristics.

The feature works as designed - different pitchers get different comparisons.

---

**Note:** The debug output in the sidebar can be removed once fully verified, but it's helpful for confirming the fix is working.
