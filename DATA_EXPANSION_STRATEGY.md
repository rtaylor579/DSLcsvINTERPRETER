# Data Expansion Strategy for Pitch Laboratory

**Goal:** Increase data available for predictions without using a database  
**Current:** 8,764 DSL pitches from 31 sessions  
**Target:** 50,000+ pitches for highly reliable predictions

## Strategy 1: Historical DSL Data (HIGHEST PRIORITY) ⭐

### Action Items:
1. **Collect Previous Seasons**
   - Request 2024 DSL season TrackMan exports
   - Request 2023 DSL season TrackMan exports
   - **Expected gain:** 20,000-40,000 pitches per season

2. **Same Processing Pipeline**
   ```bash
   # Add historical CSVs to folder
   copy "historical_2024\*.csv" "C:\SmithMachine\csv\"
   
   # Regenerate with ALL data
   python batch_transform.py "csv" "out"
   ```

3. **Benefits:**
   - Same level (DSL) = directly comparable
   - Same TrackMan system = consistent measurements
   - Same organization = familiar players/staff
   - **Estimate:** 60,000-100,000 total pitches

### Why This Is Best:
- ✅ Most relevant data (same level)
- ✅ Already have processing pipeline
- ✅ No additional code needed
- ✅ Maintains CSV-only approach

---

## Strategy 2: Other Minor League Levels

### Complex-level (Below DSL):
- **Pros:** Similar skill level, large datasets
- **Cons:** Different development stage
- **Expected gain:** 10,000-30,000 pitches

### Single-A:
- **Pros:** Next development level, good reference point
- **Cons:** Higher skill = different characteristics
- **Expected gain:** 20,000-50,000 pitches

### Implementation:
```bash
# Separate folder for different levels
mkdir C:\SmithMachine\csv_complex
mkdir C:\SmithMachine\csv_single_a

# Process separately or combined
python batch_transform.py "csv_all_levels" "out"
```

### Considerations:
- Tag pitches with level/league in processing
- Filter by level in Pitch Laboratory if needed
- May need to adjust tolerance ranges by level

---

## Strategy 3: Create Synthetic/Augmented Reference Data

### Concept:
Generate "virtual" pitches by interpolating between real pitches

### Example:
```python
# If you have:
Pitch A: 90 mph, 15" IVB, 6" HB → Miss% 25%
Pitch B: 92 mph, 15" IVB, 6" HB → Miss% 28%

# Generate synthetic:
Pitch C: 91 mph, 15" IVB, 6" HB → Miss% ~26.5%
```

### Implementation:
1. Group pitches by similar movement profiles
2. Interpolate velocity ranges
3. Use weighted averages for outcomes
4. Flag as "synthetic" with lower confidence

### Benefits:
- Fills gaps in characteristic combinations
- Increases coverage without new data collection
- Can be done entirely in Python

### Risks:
- Assumes linear relationships (may not be true)
- Could mislead if relationships are non-linear
- Need to clearly mark as estimated

---

## Strategy 4: MLB Data Integration (PUBLIC SOURCES)

### Statcast Public Data:
- **Source:** Baseball Savant (free, public)
- **Data available:** Pitch characteristics + outcomes
- **Volume:** Millions of pitches

### API Options:
```python
# PyBaseball library (free)
from pybaseball import statcast

# Download 2024 season
data = statcast(start_dt='2024-04-01', end_dt='2024-10-01')
# Result: ~700,000 pitches

# Filter and transform to match DSL schema
mlb_pitches = transform_statcast_to_schema(data)
```

### Integration Strategy:
1. Download via PyBaseball
2. Transform to match DSL schema
3. Save as separate reference CSV
4. **Important:** Flag as MLB data
5. Optionally filter by similar velocities (90-95 mph MLB = 85-90 mph DSL equivalent)

### Benefits:
- ✅ Massive dataset (millions of pitches)
- ✅ Free and legal (public data)
- ✅ Well-documented outcomes
- ✅ Already in similar format

### Considerations:
- MLB skill ≠ DSL skill (different outcomes expected)
- May need velocity/movement scaling
- Could create "MLB-adjusted" predictions
- Useful for aspirational comparisons

---

## Strategy 5: Pooled League Data

### Request Data from Other Organizations:
- Exchange anonymized data with other DSL teams
- Combine DSL data from multiple organizations
- Create league-wide reference pool

### Data Sharing Agreement:
```
- Remove identifying player information
- Keep only: pitch characteristics + outcomes
- Aggregate at league level
- Share back predictions/insights
```

### Benefits:
- ✅ Same level (DSL)
- ✅ Larger sample size
- ✅ More diverse pitching styles
- ✅ League-wide benchmarks

### Challenges:
- Privacy/competitive concerns
- Data standardization across orgs
- Legal/compliance review needed

---

## Strategy 6: Smart CSV Chunking & Caching

### Concept:
Instead of loading all data at once, load subsets intelligently

### Implementation:
```python
# Pre-compute lookup tables by pitch type & velocity range
# Store as separate CSVs:

lookup_tables/
├── fastball_88-90mph.csv     # Pre-filtered subset
├── fastball_90-92mph.csv
├── slider_80-82mph.csv
└── changeup_78-80mph.csv

# Pitch Laboratory loads only relevant subset
# Based on user's selected pitch type + current velocity
```

### Benefits:
- ✅ Faster loading (only load what's needed)
- ✅ Can handle much larger datasets
- ✅ Still CSV-based (no database)
- ✅ Scales to 100,000+ pitches

### Trade-off:
- Pre-processing step required
- Multiple files to manage
- Need smart loading logic

---

## Recommended Implementation Plan

### Phase 1: Historical DSL Data (IMMEDIATE) ⭐
**Effort:** Low (just add CSVs)  
**Impact:** HIGH (60,000-100,000 pitches)  
**Timeline:** 1 week

```bash
# Step 1: Request historical data from coaching staff
# Step 2: Add all historical CSVs to csv/ folder
# Step 3: Run batch_transform.py
# Step 4: Done!
```

**Expected outcome:**
- From 8,764 → 60,000+ pitches
- More ★★★★★ confidence ratings
- Better characteristic coverage
- All pitch types well-represented

---

### Phase 2: MLB Public Data (OPTIONAL)
**Effort:** Medium (transform format)  
**Impact:** HIGH (add millions of pitches)  
**Timeline:** 2-3 days

```python
# Install PyBaseball
pip install pybaseball

# Download & transform
from pybaseball import statcast
mlb_data = statcast(start_dt='2024-04-01', end_dt='2024-10-01')

# Convert to DSL schema
mlb_transformed = convert_statcast_to_dsl_format(mlb_data)

# Save as reference
mlb_transformed.to_csv('C:/SmithMachine/mlb_reference_pitches.csv')
```

**In Pitch Laboratory:**
- Add toggle: "Include MLB Reference Data?"
- If enabled, search both DSL + MLB pools
- Flag predictions as "MLB-adjusted"
- Show separate confidence for DSL vs MLB data

---

### Phase 3: Smart Chunking (IF NEEDED)
**Effort:** Medium-High (code changes)  
**Impact:** Enables 100,000+ pitches  
**Timeline:** 1 week

Only needed if:
- Dataset grows beyond 50,000 pitches
- Load times become slow (>5 seconds)
- Memory usage becomes issue

---

## Comparison Matrix

| Strategy | Effort | Data Gain | Relevance | Feasibility |
|----------|--------|-----------|-----------|-------------|
| **Historical DSL** | ⭐ Low | ⭐⭐⭐ 60K+ | ⭐⭐⭐⭐⭐ Same level | ⭐⭐⭐⭐⭐ Just add CSVs |
| **Other MiLB Levels** | ⭐⭐ Medium | ⭐⭐⭐ 50K+ | ⭐⭐⭐ Similar | ⭐⭐⭐⭐ Similar process |
| **Synthetic Data** | ⭐⭐⭐ High | ⭐⭐ 10K+ | ⭐⭐ Estimated | ⭐⭐⭐ Technical risk |
| **MLB Public Data** | ⭐⭐ Medium | ⭐⭐⭐⭐⭐ 700K+ | ⭐⭐ Different level | ⭐⭐⭐⭐ Free & legal |
| **Pooled League** | ⭐⭐⭐⭐ Very High | ⭐⭐⭐ 50K+ | ⭐⭐⭐⭐⭐ Same level | ⭐ Political barriers |
| **Smart Chunking** | ⭐⭐⭐ High | 0 (efficiency) | N/A | ⭐⭐⭐ Code changes |

---

## My Recommendation

### Short-term (This Week):
**Focus on Historical DSL Data** ⭐⭐⭐⭐⭐

Why:
1. Lowest effort (just add CSVs)
2. Highest relevance (same level)
3. Immediate 7-10x data increase
4. No code changes needed
5. Same processing pipeline

**Action:**
Request 2024 and 2023 DSL TrackMan exports from your org.

---

### Medium-term (This Month):
**Add MLB Reference Data** ⭐⭐⭐⭐

Why:
1. Free and legal (public Statcast data)
2. Massive dataset (700K+ pitches)
3. Useful for aspirational comparisons
4. Can be downloaded in 10 minutes

**Action:**
I can write a script to download and transform MLB data if you want.

---

### Long-term (Next Quarter):
**Smart Chunking (if needed)**

Only if dataset exceeds 50K pitches AND performance becomes issue.

---

## Immediate Next Steps

1. **Contact your coaching/analytics staff:**
   > "Can I get TrackMan CSV exports from 2024 and 2023 DSL seasons?"

2. **When you receive files:**
   ```bash
   # Copy to csv folder
   copy "historical_data\*.csv" "C:\SmithMachine\csv\"
   
   # Regenerate
   cd C:\SmithMachine
   python batch_transform.py "csv" "out"
   
   # Reload dashboard
   # Click "Clear Cache & Reload"
   ```

3. **Expected result:**
   - 8,764 → 60,000+ pitches
   - Much better Pitch Laboratory predictions
   - Higher confidence ratings across the board

---

## MLB Data Integration (Optional)

If you want MLB data, I can create a script that:
1. Downloads Statcast data (free)
2. Transforms to DSL schema
3. Creates separate MLB reference CSV
4. Adds toggle in Pitch Laboratory to include/exclude MLB data

Would you like me to build this? Takes about 1 hour.

---

**Bottom Line:** The best approach is to collect more DSL historical data. It's the lowest effort, highest relevance option. Adding 2-3 years of historical DSL data could give you 60,000-100,000 pitches with zero code changes.

MLB data is a good supplement but should be clearly flagged as "reference only" since skill levels differ.
