# DSL Player Filter Implementation

**Date:** November 20, 2025  
**Requirement:** Show only DSL players in dropdowns (except MLB Comps page)  
**Status:** ✅ COMPLETE

## Objective

**Problem:** 
- Dashboard shows all 935 players (122 DSL + 810+ MLB)
- Coaches/analysts don't need to see individual MLB pitchers
- MLB data only needed for context in Pitch Laboratory predictions

**Solution:**
- Filter all player dropdowns to show DSL players only
- MLB data still used "behind the scenes" for hexbins and predictions
- Exception: MLB Comps page still shows MLB players (that's the point)

## Implementation

### Pages Modified

#### 1. Leaderboards (Page 1) ✅
**File:** `pages/1_Leaderboards.py`

**Change:**
```python
# Filter to DSL players only (exclude MLB reference data)
if 'DataSource' in pitches.columns:
    pitches = pitches[pitches['DataSource'] == 'DSL'].copy()
```

**Location:** Line 27 (after data load, before filters)

**Impact:**
- Leaderboard now shows 122 DSL pitchers only
- No MLB players in rankings
- Stats calculated from DSL data only

---

#### 2. Player Pages (Page 3) ✅
**File:** `pages/3_Player_Pages.py`

**Change:**
```python
# Filter to DSL players only (exclude MLB reference data)
if 'DataSource' in pitches.columns:
    dsl_player_ids = pitches[pitches['DataSource'] == 'DSL']['PitcherID'].unique()
    roster = roster[roster['PlayerID'].isin(dsl_player_ids)].copy()
```

**Location:** Line 25 (after roster load, before player dropdown)

**Impact:**
- Player dropdown shows 122 DSL players only
- Individual player pages only available for DSL pitchers
- MLB players completely hidden

---

#### 3. Pitch Movement (Page 4) ✅
**File:** `pages/4_Pitch_Movement.py`

**Change:**
```python
# Filter to DSL players only (exclude MLB reference data)
if 'DataSource' in pitches.columns:
    pitches = pitches[pitches['DataSource'] == 'DSL'].copy()
```

**Location:** Line 29 (after data load check)

**Impact:**
- Movement plots show DSL players only
- "All Players" option aggregates DSL only
- MLB data excluded from visualizations

---

#### 4. Pitch Deltas (Page 5) ✅
**File:** `pages/5_Pitch_Deltas.py`

**Change:**
```python
# Filter to DSL players only (exclude MLB reference data)
if 'DataSource' in pitches.columns:
    pitches = pitches[pitches['DataSource'] == 'DSL'].copy()
```

**Location:** Line 29 (after data load check)

**Impact:**
- Delta calculations for DSL players only
- No MLB comparisons in this view

---

#### 5. Pitch Laboratory (Page 7) ✅
**File:** `pages/7_Pitch_Laboratory.py`

**Change:**
```python
# Filter to DSL players only (exclude MLB reference data)
player_pitches_for_selection = pitches.copy()
if 'DataSource' in pitches.columns:
    player_pitches_for_selection = pitches[pitches['DataSource'] == 'DSL'].copy()

# Player selection (DSL only)
players = sorted([(pid, name) for pid, name in zip(
    player_pitches_for_selection["PitcherID"].dropna().unique(), 
    player_pitches_for_selection["PitcherName"].dropna().unique())], 
    key=lambda x: str(x[1]))
```

**Location:** Line 45 (in sidebar, before player dropdown)

**Impact:**
- Player dropdown shows 122 DSL pitchers only
- **BUT** MLB data still used in hexbins and predictions
- MLB data provides context without cluttering UI

**Key Point:**
- Variable `player_pitches_for_selection` is DSL-only (for dropdown)
- Variable `pitches` still has ALL data (DSL + MLB) for hexbins
- This is intentional and correct!

---

#### 6. MLB Comps (Page 6) ✅ NOT MODIFIED
**File:** `pages/6_MLB_Comps.py`

**NO CHANGES MADE**

**Reason:**
- Purpose of this page is to show MLB comparisons
- Needs to display both DSL and MLB pitchers
- Loads separate MLB reference file
- Should remain unchanged

**Behavior:**
- Still shows all pitchers (DSL + MLB)
- This is correct and expected

---

## How It Works

### Before Filter:
```
Player Dropdown:
  ├── Acosta, Juan (DSL)
  ├── Burnes, Corbin (MLB)
  ├── Cole, Gerrit (MLB)
  ├── ... (935 total)
  └── Wheeler, Zack (MLB)
```

### After Filter:
```
Player Dropdown (all pages except MLB Comps):
  ├── Acosta, Juan (DSL)
  ├── Cruz, Miguel (DSL)
  ├── ... (122 total)
  └── Reyes, Raudy (DSL)

MLB Comps Page (unchanged):
  ├── Acosta, Juan (DSL)
  ├── Burnes, Corbin (MLB)
  ├── ... (935 total)
  └── Wheeler, Zack (MLB)
```

### MLB Data Still Used:
Despite filtering UI, MLB data is still used for:
- ✅ Hexbin plots (population context)
- ✅ Predictions (finding similar pitches)
- ✅ Confidence ratings (larger sample sizes)
- ✅ Characteristic distributions

**MLB data is "behind the scenes" - used but not selectable**

---

## Testing Checklist

After launching dashboard:

### ✅ Leaderboards (Page 1)
- [ ] Only shows 122 DSL pitchers
- [ ] No MLB names in list
- [ ] Rankings make sense

### ✅ Player Pages (Page 3)
- [ ] Dropdown shows 122 DSL pitchers
- [ ] Can select any DSL pitcher
- [ ] No MLB players selectable

### ✅ Pitch Movement (Page 4)
- [ ] Player dropdown shows DSL only
- [ ] "All Players" aggregates DSL only
- [ ] Plots work correctly

### ✅ Pitch Deltas (Page 5)
- [ ] Player dropdown shows DSL only
- [ ] Delta calculations work
- [ ] No MLB comparisons

### ✅ Pitch Laboratory (Page 7)
- [ ] Player dropdown shows DSL only (122 pitchers)
- [ ] Hexbin shows data from DSL + MLB (231K+ pitches)
- [ ] Predictions use DSL + MLB data
- [ ] Caption shows "5,928 DSL + 225,615 MLB" for Fastball

### ✅ MLB Comps (Page 6)
- [ ] Shows ALL pitchers (DSL + MLB)
- [ ] Can select MLB pitchers
- [ ] Comparisons work

---

## Edge Cases Handled

### 1. DataSource Column Missing
**Scenario:** Old data without DataSource column

**Handling:**
```python
if 'DataSource' in pitches.columns:
    # Filter code
```

**Result:** If column doesn't exist, no filtering (backward compatible)

### 2. No DSL Players
**Scenario:** Dataset with only MLB data (unlikely but possible)

**Handling:**
```python
if not players:
    st.error("No DSL players found in data")
    st.stop()
```

**Result:** Clear error message instead of crash

### 3. MLB Comps Page
**Scenario:** Should this be filtered?

**Handling:** NO - intentionally left unchanged

**Result:** MLB Comps page still functional

---

## Performance Impact

**Before:**
- 935 players in dropdowns (slow scrolling)
- Long list to search through

**After:**
- 122 players in dropdowns (fast)
- Easy to find DSL players
- Much better UX

**Data Processing:**
- No performance impact
- Filter happens once at load
- All downstream logic unchanged

---

## Benefits

### 1. Cleaner UI
- ✅ Only relevant players shown
- ✅ Faster player selection
- ✅ Less confusion for coaches

### 2. MLB Data Still Works
- ✅ Hexbins still show full population
- ✅ Predictions still highly confident
- ✅ 700K+ MLB pitches still utilized

### 3. Proper Context
- ✅ DSL players = selectable and viewable
- ✅ MLB data = context and reference
- ✅ Clear separation of concerns

### 4. Flexible
- ✅ Easy to modify if requirements change
- ✅ Can add toggle in future if needed
- ✅ Backward compatible

---

## Future Enhancements (Optional)

### 1. Add "Include MLB Players" Toggle
If coaches ever want to see MLB players:

```python
with st.sidebar:
    show_mlb = st.checkbox("Include MLB Reference Players", value=False)
    
    if show_mlb:
        # Show all players
    else:
        # Show DSL only (current behavior)
```

**Effort:** Low  
**Value:** Flexibility for advanced users

### 2. Add Level Filter
If you add more levels (Single-A, Complex, etc.):

```python
with st.sidebar:
    levels = st.multiselect("Levels", ["DSL", "Single-A", "MLB"], default=["DSL"])
    pitches = pitches[pitches['DataSource'].isin(levels)]
```

**Effort:** Low  
**Value:** Multi-level support

### 3. Add Visual Indicator
Show which players are DSL vs MLB (if toggle added):

```python
player_names_with_level = [f"{name} (DSL)" if is_dsl else f"{name} (MLB)" 
                           for name, is_dsl in players]
```

**Effort:** Low  
**Value:** Clarity when both are shown

---

## Summary

**What Changed:**
- 5 pages modified (all except MLB Comps)
- Player dropdowns now show DSL only
- MLB data still used behind the scenes

**What Stayed the Same:**
- MLB Comps page unchanged
- Pitch Laboratory still uses MLB data for predictions
- Hexbins still show full population
- All functionality preserved

**Result:**
- ✅ Clean, focused UI for DSL player development
- ✅ MLB data provides context without clutter
- ✅ Best of both worlds

---

**Status:** ✅ IMPLEMENTED  
**Testing:** Ready for user validation  
**Next:** Launch dashboard and verify behavior
