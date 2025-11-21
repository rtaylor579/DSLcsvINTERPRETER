# Pitch Outcome Lookup Tables

**Generated:** January 2025  
**Purpose:** Empirical outcome prediction for Pitch Laboratory feature  
**Method:** Binned DSL pitch data by characteristics, calculated actual outcomes  

## Overview

These lookup tables power the **Hypothetical Pitch Laboratory** - allowing coaches to ask "what if?" questions like:
- "What if Reyes added 2 mph to his fastball?"
- "What if Marine's slider had 3 more inches of sweep?"

The system looks up pitches with similar characteristics and returns their actual outcomes.

## Binning Strategy

### Why 3 Dimensions (Velo + IVB + HB)?

We tested 6-dimensional binning (Velo, IVB, HB, VAA, HAA, Extension) but the data was too sparse:
- 677 RHP fastballs → 664 unique 6D bins = <2 pitches per bin ❌
- 677 RHP fastballs → 195 unique 3D bins = ~3-4 pitches per bin ✓

**Solution:** Use core dimensions (Velo, IVB, HB) for binning, store average VAA/HAA/Extension for display.

### Bin Sizes

**Velocity: 2 mph bins**
- Examples: [84, 86), [86, 88), [88, 90), etc.
- Rationale: 1 mph bins too granular (60 bins → 0 usable), 3 mph too coarse
- Trade-off: 2 mph balances precision vs sample size

**Induced Vert Break: 3 inch bins**
- Examples: [9, 12), [12, 15), [15, 18), etc.
- Rationale: Movement varies widely, 3" captures meaningful differences
- Covers range: -9" to 24+" (all pitch types)

**Horiz Break: 3 inch bins**
- Examples: [-24, -21), [-21, -18), ..., [21, 24), etc.
- Rationale: Same as IVB
- Symmetric for both RHP and LHP

### Minimum Pitches Per Bin

**Min: 5 pitches**
- With min=10: Only 18 bins total ❌
- With min=5: 60 bins total ✓
- Trade-off: Lower threshold = more coverage, but less statistical confidence

**Confidence Levels:**
- 50+ pitches: ★★★★★ Excellent
- 30-49: ★★★★☆ Good
- 20-29: ★★★☆☆ Fair
- 10-19: ★★☆☆☆ Limited
- 5-9: ★☆☆☆☆ Very Limited

## Generated Tables

### Fastball_RHP_outcomes.csv
- **45 bins** covering 400 pitches
- Best coverage in dataset
- Velocity range: 84-94 mph
- IVB range: 9-21 inches
- HB range: 3-18 inches

### Fastball_LHP_outcomes.csv
- **7 bins** covering 42 pitches
- Limited but usable
- Velocity range: 84-90 mph

### ChangeUp_LHP_outcomes.csv
- **5 bins** covering 40 pitches
- Moderate coverage
- Velocity range: 74-86 mph

### Slider_RHP_outcomes.csv
- **2 bins** covering 12 pitches
- Very limited - use with caution
- More data needed

### Curveball_RHP_outcomes.csv
- **1 bin** covering 5 pitches
- Minimal coverage
- Essentially a single data point

## Outcome Metrics

Each bin contains:

**Primary Metrics:**
- **Miss%**: % of pitches that miss the bat (primary outcome)
- **Whiff%**: % of swings that miss
- **Swing%**: % of pitches swung at
- **Chase%**: % of out-of-zone pitches swung at
- **Zone%**: % of pitches in the strike zone

**Supplemental:**
- **AvgVAA**: Average vertical approach angle (degrees)
- **AvgHAA**: Average horizontal approach angle (degrees)
- **AvgExt**: Average extension (feet)
- **AvgLocHeight**: Average plate location height
- **AvgLocSide**: Average plate location side
- **Pitches**: Sample size (for confidence)

## Usage in Pitch Laboratory

### Lookup Process

1. **User selects pitcher** (e.g., Reyes, Raudy)
2. **Select pitch type** (e.g., Fastball)
3. **System calculates current averages**:
   - Velo: 91.2 mph
   - IVB: 15.3"
   - HB: -7.2"

4. **User adjusts a value** (e.g., +2 mph)
   - New Velo: 93.2 mph
   - IVB: 15.3" (unchanged)
   - HB: -7.2" (unchanged)

5. **System finds matching bin**:
   - VeloBin: [92, 94)
   - IVB_Bin: [15, 18)
   - HB_Bin: [-9, -6)

6. **Returns outcomes from that bin**:
   - Miss%: 27.8%
   - Whiff%: 35.4%
   - Based on 12 similar pitches
   - Confidence: ★★☆☆☆ Limited

### Handling Missing Bins

If exact bin doesn't exist (e.g., 99 mph fastball):

**Option 1: Nearest Neighbor**
- Find closest bin using weighted Euclidean distance
- Weight: Velo (2x), IVB (1.5x), HB (1.5x)
- Return outcomes with confidence penalty

**Option 2: Extrapolation Warning**
- Show "No similar pitches in database"
- Reduce confidence to ★☆☆☆☆
- Gray out prediction

## Data Quality Notes

### Coverage Gaps

**Good Coverage:**
- RHP Fastballs: 84-94 mph, most movement combos ✓
- LHP Changeups: 74-86 mph ✓

**Limited Coverage:**
- LHP Fastballs: Only 7 bins
- RHP Sliders: Only 2 bins
- All Curveballs: Minimal data

**No Coverage:**
- Cutters (too few in dataset)
- Sinkers (too few in dataset)
- Splitters (too few in dataset)

### Recommendations

**For Production Use:**
1. Collect more game data (target: 5,000+ pitches)
2. Focus on main pitch types (FB, SL, CH)
3. Consider combining across seasons
4. Potentially pool similar pitch types (Slider + Sweeper)

**For Current Prototype:**
1. Use RHP Fastballs (best data)
2. Show confidence levels clearly
3. Gray out predictions with <10 pitches
4. Add disclaimer for limited bins

## Future Enhancements

### Add More Dimensions

Once dataset grows larger:
- Add VAA bins (currently just averaged)
- Add HAA bins
- Add Extension bins
- Separate by count context (0-0, 0-2, etc.)

### Context Filters

Allow filtering by:
- Batter handedness (vs RHH, vs LHH)
- Count situation
- In zone vs out of zone
- Game situation (runners on, etc.)

### MLB Comparison

Combine with MLB reference data:
- Show DSL outcomes vs MLB outcomes for similar characteristics
- "This would be 85th percentile in MLB"

### Optimize for Outcome

"What characteristics maximize Miss%?"
- Run optimization across all bins
- Find optimal velo/movement combo
- Show "ideal pitch" recommendations

## Regenerating Tables

To regenerate with different parameters:

```python
from utils.pitch_laboratory import generate_all_lookup_tables

summary = generate_all_lookup_tables(
    pitches_csv_path='C:/SmithMachine/out/pitches.csv',
    output_dir='C:/SmithMachine/lookup_tables',
    min_pitches=5  # Adjust threshold
)
```

To change bin sizes, edit functions in `utils/pitch_laboratory.py`:
- `create_velocity_bins()` - Currently 2 mph
- `create_movement_bins()` - Currently 3 inches
- `create_angle_bins()` - Currently 2 degrees
- `create_extension_bins()` - Currently 0.5 feet

## Technical Notes

### File Format

CSV with columns:
```
VeloBin,IVB_Bin,HB_Bin,AvgVAA,AvgHAA,AvgExt,Pitches,Miss%,Whiff%,Swing%,Chase%,Zone%,AvgLocHeight,AvgLocSide
[86, 88),[12, 15),[9, 12),-5.36,-0.25,6.17,11,9.1,25.0,36.4,18.2,48.7,2.45,-0.82
```

### Bin String Format

Bins use pandas interval notation:
- `[86, 88)` = 86 ≤ x < 88 (left-closed, right-open)
- Allows clean non-overlapping bins

### Handedness

Separate tables by pitcher handedness:
- `_RHP_outcomes.csv` for right-handed pitchers
- `_LHP_outcomes.csv` for left-handed pitchers

RHP and LHP have different movement profiles, so must be separated.

## Summary Statistics

**Total Coverage:**
- 5 tables generated
- 60 unique bins
- 499 pitches analyzed (38% of 1,296 total)

**By Pitch Type:**
| Pitch Type | Hand | Bins | Pitches | Avg Miss% |
|------------|------|------|---------|-----------|
| Fastball   | RHP  | 45   | 400     | 7.9%      |
| Fastball   | LHP  | 7    | 42      | 12.4%     |
| ChangeUp   | LHP  | 5    | 40      | 14.6%     |
| Slider     | RHP  | 2    | 12      | 34.3%     |
| Curveball  | RHP  | 1    | 5       | 0.0%      |

**Observations:**
- Sliders have highest Miss% (makes sense - breaking balls harder to hit)
- Fastballs lower Miss% (hittable pitch)
- Small sample curveball at 0% likely SSS (Small Sample Size)

---

**Generated by:** `pitch_laboratory.py`  
**Last Updated:** January 2025  
**For Questions:** Check PITCH_LABORATORY_DESIGN.md
