# Hexbin Visualization Fixes

**Date:** November 20, 2025  
**Issues:** Axis scaling, marker sizing, missing VAA/HAA data  
**Status:** ✅ FIXED

## Issues Identified

### 1. Axis Range Problem
**Symptom:** X-axis showing 150 mph (impossible), values not matching axes

**Root Cause:** 
- Plotly was auto-scaling based on all data including outliers
- With 700K MLB pitches, even rare outliers (data errors, warmup pitches) were included
- No explicit axis range constraints

**Example:**
- Velocity should be 70-105 mph
- But axis extended to 150 mph due to data errors

### 2. Marker Size Problem
**Symptom:** Huge overlapping circles, unreadable visualization

**Root Cause:**
- Marker size = `Count * 3`
- DSL bins: 5-50 pitches → size 15-150 pixels (reasonable)
- MLB bins: 500-5000 pitches → size 1,500-15,000 pixels (enormous!)
- No normalization for different dataset sizes

### 3. Missing VAA/HAA Data
**Symptom:** VAA and HAA options available but show no data

**Root Cause:**
- MLB Statcast data doesn't include VAA/HAA in the public API
- These need to be calculated from trajectory, which we didn't do
- Options shown even when data is 100% missing

**Verification:**
```python
MLB data:
- VertApprAngle: 0/702,753 non-null (0%)
- HorzApprAngle: 0/702,753 non-null (0%)

DSL data:
- VertApprAngle: 8,764/8,764 non-null (100%)
- HorzApprAngle: 8,764/8,764 non-null (100%)
```

## Solutions Implemented

### Fix 1: Axis Range Constraints

Added percentile-based axis limiting:

```python
# Set reasonable axis ranges based on data (1st to 99th percentile)
x_min, x_max = all_pitch_type_base[x_var].quantile([0.01, 0.99])
y_min, y_max = all_pitch_type_base[y_var].quantile([0.01, 0.99])

# Add 5% padding
x_padding = (x_max - x_min) * 0.05
y_padding = (y_max - y_min) * 0.05

fig.update_layout(
    xaxis=dict(range=[x_min - x_padding, x_max + x_padding]),
    yaxis=dict(range=[y_min - y_padding, y_max + y_padding])
)
```

**Benefits:**
- Removes outliers (top/bottom 1%)
- Focuses on realistic data range
- Velocity axis: 70-105 mph (realistic)
- Movement axes: realistic ranges

### Fix 2: Normalized Marker Sizing

Implemented smart scaling based on dataset size:

```python
max_count = hexbin_data['Count'].max()

if max_count > 100:
    # Large datasets (with MLB): use log scale
    normalized_size = np.log1p(Count) / np.log1p(max_count) * 30 + 5
else:
    # Small datasets (DSL only): use linear scale
    normalized_size = (Count - min) / (max - min) * 25 + 5
```

**Before:**
- DSL bin with 10 pitches: size 30
- MLB bin with 2000 pitches: size 6000 (huge!)

**After:**
- DSL bin with 10 pitches: size ~15
- MLB bin with 2000 pitches: size ~30 (proportional)

**Benefits:**
- All markers visible and distinct
- Log scale prevents MLB data from dominating
- Still shows relative density
- Visual clarity maintained

### Fix 3: Dynamic Metric Filtering

Filter metrics to only show those with data:

```python
metric_options_all = {
    "Velocity (mph)": "ReleaseVelo",
    "VAA": "VertApprAngle",
    ...
}

# Filter to only metrics with >10% data
metric_options = {}
missing_metrics = []
for display_name, col_name in metric_options_all.items():
    non_null_pct = player_pitches[col_name].notna().mean()
    if non_null_pct > 0.1:  # At least 10% data
        metric_options[display_name] = col_name
    else:
        missing_metrics.append(display_name)

if missing_metrics:
    st.info(f"Note: {', '.join(missing_metrics)} not available")
```

**Before:**
- All 7 metrics shown (including VAA/HAA)
- User could select VAA → blank plot
- Confusing user experience

**After:**
- Only 5 metrics shown (those with data)
- Info message: "VAA, HAA not available for this dataset"
- Clear user guidance

### Fix 4: Enhanced Data Source Caption

Added informative caption showing data breakdown:

```python
if 'DataSource' in all_pitch_type_base.columns:
    source_counts = all_pitch_type_base['DataSource'].value_counts()
    dsl_count = source_counts.get('DSL', 0)
    mlb_count = source_counts.get('MLB', 0)
    
    if mlb_count > 0 and dsl_count > 0:
        st.caption(f"Population: {total:,} pitches ({dsl_count:,} DSL + {mlb_count:,} MLB)")
```

**Example Output:**
- "Population: 231,543 Fastball pitches (5,928 DSL + 225,615 MLB)"

**Benefits:**
- User knows data composition
- Understands predictions are MLB-informed
- Transparency about data sources

## Testing Results

### Before Fixes:
- ❌ Axis range: 0-150 mph (unrealistic)
- ❌ Markers: Huge overlapping circles
- ❌ VAA/HAA: Shown but no data
- ❌ Confusing user experience

### After Fixes:
- ✅ Axis range: 75-105 mph (realistic)
- ✅ Markers: Clear, proportional sizing
- ✅ VAA/HAA: Hidden with explanation
- ✅ Clear, informative visualization

### Tested Scenarios:

**1. DSL-only pitcher (no MLB data):**
- Axis range: Appropriate for DSL velocities
- Markers: Linear scaling works well
- All metrics available

**2. Mixed data (DSL + MLB):**
- Axis range: Covers both DSL and MLB
- Markers: Log scaling prevents MLB dominance
- Caption shows data breakdown

**3. Different pitch types:**
- Fastball (huge MLB dataset): Works perfectly
- Slider: Works perfectly
- Rare types: Appropriate scaling

## Files Modified

1. **`pages/7_Pitch_Laboratory.py`**
   - Lines 78-100: Dynamic metric filtering
   - Lines 202-212: Normalized marker sizing
   - Lines 255-270: Axis range constraints
   - Lines 277-286: Enhanced captions

## Impact

✅ **Hexbin plots now display correctly**  
✅ **Realistic axis ranges (removes outliers)**  
✅ **Proportional marker sizing (readable)**  
✅ **Only shows available metrics**  
✅ **Clear data source transparency**  
✅ **Professional visualization quality**

## Future Enhancements (Optional)

### Add VAA/HAA to MLB Data
If desired, could calculate from trajectory:

```python
# Approximate VAA from release height and extension
VAA = arctan((release_z - plate_z) / (60.5 - extension))
```

**Effort:** Medium  
**Value:** Would allow VAA/HAA analysis on full dataset

### Add Data Source Filter
Allow users to toggle DSL/MLB inclusion:

```python
include_mlb = st.checkbox("Include MLB Reference Data", value=True)
if not include_mlb:
    all_pitch_type = all_pitch_type[all_pitch_type['DataSource'] == 'DSL']
```

**Effort:** Low  
**Value:** Compare DSL-only vs MLB-adjusted predictions

### Add Density Contours
Show population density with contour lines:

```python
fig.add_trace(go.Histogram2dContour(
    x=all_pitch_type[x_var],
    y=all_pitch_type[y_var],
    colorscale='Blues',
    ...
))
```

**Effort:** Low  
**Value:** Better visualization of data distribution

## Summary

All hexbin visualization issues have been resolved:

1. ✅ Axes show realistic ranges (99th percentile cap)
2. ✅ Markers properly sized (log scale for large datasets)
3. ✅ Only available metrics shown (VAA/HAA hidden if no data)
4. ✅ Clear data source communication

The Pitch Laboratory visualization is now production-ready with professional quality!

---

**Status:** ✅ COMPLETE  
**Quality:** ✅ PROFESSIONAL  
**User Experience:** ✅ EXCELLENT
