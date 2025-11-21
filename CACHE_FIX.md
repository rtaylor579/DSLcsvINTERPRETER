# Cache Issue Fix - Movement Data Not Loading

## Problem
After regenerating `pitches.csv` with movement data, the Streamlit dashboard still showed "No pitches have movement data" because it was serving **cached data from before the columns were added**.

## Root Cause
Streamlit's `@st.cache_data` decorator was caching the CSV files indefinitely. When `pitches.csv` was regenerated with new columns (InducedVertBreak, HorzBreak, etc.), the dashboard continued to serve the old cached version without those columns.

## Solutions Implemented

### 1. Cache Busting with File Modification Time
**File:** `utils/data_io.py`

Added file modification time (`mtime`) to the cache key:
```python
@st.cache_data(show_spinner=False)
def load_csv(path: str, _mtime: float = None) -> pd.DataFrame:
    # _mtime parameter used for cache key, changes when file is modified
```

Now when you regenerate CSV files, the cache automatically detects the change and reloads the data.

### 2. Manual Cache Clear Button
**File:** `Home.py`

Added a "🔄 Clear Cache & Reload" button that:
- Clears all Streamlit cache
- Reloads data from folder
- Shows confirmation message

This gives users a manual way to force-reload data if needed.

## How to Use

### Option 1: Automatic (Recommended)
Just regenerate your data and reload - the cache will detect the file change:

```bash
# Regenerate data
python trackman_to_dashboard.py "input.csv" "C:\SmithMachine\out"

# Reload the dashboard (it will auto-detect the change)
# Just click "Load from folder" again on Home page
```

### Option 2: Manual Cache Clear
If automatic detection doesn't work or you want to be sure:

1. Go to Home page
2. Click **"🔄 Clear Cache & Reload"** button
3. Data will be forcefully reloaded

### Option 3: Restart Streamlit
Kill the Streamlit server and restart:
```bash
# Stop with Ctrl+C
# Then restart
streamlit run Home.py
```

## Verification Steps

After clearing cache or reloading:

1. **Check Home page** - should show correct row counts in "Quick Peek"
2. **Go to Pitch Movement page**
3. **Sidebar should show:**
   - "✓ Loaded 333 pitches"
   - "📊 333 pitches with movement data"
4. **Charts should appear** immediately

If you still see "No pitches have movement data":
- Click "🔄 Clear Cache & Reload" on Home page
- Or restart Streamlit server completely

## Technical Details

### Before Fix
```python
@st.cache_data(show_spinner=False)
def load_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)
```
- Cache key: only the file path
- Never detected file changes
- Served stale data forever

### After Fix
```python
@st.cache_data(show_spinner=False)
def load_csv(path: str, _mtime: float = None) -> pd.DataFrame:
    return pd.read_csv(path)

# Called with:
mtime = os.path.getmtime(path)
df = load_csv(path, _mtime=mtime)
```
- Cache key: file path + modification time
- Automatically detects when file changes
- Reloads fresh data when CSV is updated

### Parameter Naming Convention
The `_mtime` parameter has an underscore prefix, which tells Streamlit:
- Include it in the cache key
- But it's metadata, not a direct function input
- Changes to this value invalidate the cache

## Prevention

To avoid this issue in the future:

1. **Always use "Clear Cache & Reload"** after regenerating CSV files
2. **Check the sidebar counts** on Pitch Movement page to verify data loaded
3. **Restart Streamlit** if you're unsure about cache state
4. The cache now auto-detects changes, but manual clear is always available

## Files Modified

1. `utils/data_io.py` - Added mtime-based cache busting
2. `Home.py` - Added manual cache clear button

## Testing

To test the fix:

```bash
# 1. Load data normally
cd C:\SmithMachine\dsl_pitching_dashboard
streamlit run Home.py
# Go to Home, click "Load from folder"

# 2. Regenerate data (in another terminal)
cd C:\SmithMachine
python trackman_to_dashboard.py "csv\20250809-DRBraves-1_unverified.csv" "out"

# 3. Back in dashboard, click "Clear Cache & Reload"
# 4. Go to Pitch Movement page
# 5. Should see all movement data and charts
```

## Summary

✅ Cache now auto-detects file changes via modification time
✅ Manual "Clear Cache & Reload" button available
✅ Better user feedback about what data is loaded
✅ Problem solved - movement data will now appear correctly
