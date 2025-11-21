# Stuff Grader Implementation Plan

**Date:** January 2025  
**Goal:** Build a pitch quality grading system for DSL pitchers  
**Status:** 🎯 Planning Phase

## What is "Stuff"?

**Stuff** = The quality/nastiness of a pitch based on its physical characteristics, independent of location or context.

**Key Components:**
1. **Velocity** - How hard the pitch is thrown
2. **Movement** - How much the pitch breaks (horizontal & vertical)
3. **Deception** - Release point, extension, approach angle
4. **Spin** - Spin rate and efficiency

**NOT included in Stuff:**
- Location (that's "command")
- Game context (count, batter, etc.)
- Outcome (hit/miss - that's "results")

## Data Available

### ✅ We Have:

**Velocity:**
- `ReleaseVelo` - Pitch velocity at release

**Movement:**
- `HorzBreak` - Horizontal break (inches)
- `InducedVertBreak` - Induced vertical break (inches)

**Release Metrics:**
- `Extension` - Release extension (feet)
- `RelHeight` - Release height (feet)
- `RelSide` - Release side (feet)

**Spin:**
- `SpinRate` - Spin rate (RPM)

**Pitch Type:**
- `TaggedPitchType` - FB, SL, CH, CB, etc.

**Outcomes (for validation):**
- `IsMiss` - Whiff tracking
- `IsSwing` - Swing tracking
- `IsInZone` - Zone tracking

### ❌ We Don't Have:

- `SpinAxis` - Direction of spin
- `Tilt` - Clock-face spin direction
- MLB comparison baselines built-in
- Pre-trained Stuff+ models

## Stuff Grading Approaches

### Option 1: MLB-Relative Model (Most Common)

**Concept:** Compare each pitch to MLB average for that pitch type

**Formula (simplified):**
```
Stuff+ = 100 + (StdDevsFromMLBAverage * 10)
```

**Pros:**
- Industry standard
- Easy to interpret (100 = MLB average)
- Can use our MLB reference data

**Cons:**
- Need MLB baselines for each pitch type
- DSL vs MLB context difference
- May not be fair to developing pitchers

### Option 2: Percentile-Based (Within DSL)

**Concept:** Rank each pitch against other DSL pitches of same type

**Formula:**
```
Stuff Grade = Percentile(velo, movement, etc. vs DSL population)
```

**Pros:**
- Fair comparison (DSL vs DSL)
- No MLB data needed
- Shows who's best in current group

**Cons:**
- Doesn't show MLB readiness
- Scale is relative to small sample
- Harder to compare across years

### Option 3: Weighted Feature Score

**Concept:** Weight key metrics by importance, normalize, and sum

**Formula:**
```
Stuff Score = (VeloScore * 0.4) + (MovementScore * 0.4) + (ReleaseScore * 0.2)
```

**Pros:**
- Full control over weights
- Can customize by pitch type
- Transparent methodology

**Cons:**
- Subjective weights
- Need to determine scaling
- Not industry-standard metric

### Option 4: Hybrid Approach (RECOMMENDED)

**Combine MLB benchmarks with DSL percentiles:**

1. **Score vs MLB baseline** (shows readiness)
2. **Rank within DSL** (shows relative standing)
3. **Display both** (comprehensive view)

**Example Output:**
```
Fastball Stuff:
├─ Stuff+ vs MLB: 92 (Below average)
├─ DSL Rank: 3rd / 24 pitchers (Top 13%)
└─ Grade: 60 (Above Average for DSL)
```

## Recommended Implementation: Hybrid Model

### Phase 1: Build Scoring Engine

**1. Create MLB Baselines**
- Use our MLB reference CSV
- Calculate mean & std dev for each pitch type
- Metrics: Velo, HorzBreak, InducedVert, SpinRate

**2. Create Scoring Functions**
```python
def calculate_pitch_stuff(pitch_data, pitch_type, mlb_baselines):
    # Velocity component
    velo_score = z_score(pitch_velo, mlb_mean_velo, mlb_std_velo)
    
    # Movement component  
    movement_score = (
        z_score(horz_break, mlb_mean_horz, mlb_std_horz) +
        z_score(ivb, mlb_mean_ivb, mlb_std_ivb)
    ) / 2
    
    # Weighted combination
    stuff_plus = 100 + (velo_score * 5 + movement_score * 5)
    
    return stuff_plus
```

**3. Calculate DSL Percentiles**
```python
def calculate_dsl_percentile(pitcher_stuff_scores, current_score):
    return percentileofscore(pitcher_stuff_scores, current_score)
```

**4. Assign Scouting Grades**
```python
def percentile_to_grade(percentile):
    # 20-80 scouting scale
    if percentile >= 95: return 80  # Elite
    elif percentile >= 75: return 70  # Plus-plus
    elif percentile >= 60: return 60  # Above average
    elif percentile >= 40: return 50  # Average
    elif percentile >= 25: return 40  # Below average
    else: return 30  # Well below
```

### Phase 2: Build UI (New Page: "7_Stuff_Grader.py")

**Layout:**

```
🎯 Pitch Stuff Grader
====================

[Select Pitcher: ____________v]
[Select Pitch Type: All | FB | SL | CH | CB]

┌─────────────────────────────────────────┐
│ OVERALL STUFF SUMMARY                    │
├─────────────────────────────────────────┤
│ Rank: #3 / 24 pitchers                  │
│ Average Stuff+: 95.3                    │
│ DSL Grade: 60 (Above Average)           │
└─────────────────────────────────────────┘

BY PITCH TYPE
═════════════

┌─ FASTBALL ────────────────────┐
│ Stuff+: 98 (Near Average)     │
│ DSL Rank: 2 / 24 (Top 8%)    │
│ Grade: 70 (Plus-Plus)         │
│                                │
│ Velo: 92.3 mph (45th %ile)    │
│ Movement: 14.2" (65th %ile)   │
│ Spin: 2250 rpm (55th %ile)    │
└────────────────────────────────┘

[Similar cards for SL, CH, etc.]

DETAILED BREAKDOWN
══════════════════
[Table with pitch-by-pitch stuff scores]

STUFF vs RESULTS
════════════════
[Scatter: Stuff Score vs Whiff Rate]
[Shows if stuff translates to results]
```

### Phase 3: Advanced Features

1. **Stuff Leaderboards**
   - By pitch type
   - Overall average
   - Best single pitch

2. **Stuff Trends**
   - Over time (if multiple games)
   - By count
   - vs handedness

3. **Stuff vs Results Analysis**
   - Whiff rate vs stuff score
   - Expected vs actual performance
   - "Overperformers" and "Underperformers"

4. **Pitcher Profiles**
   - Stuff shape (radar chart)
   - Strengths/weaknesses by component
   - Comp to MLB pitcher stuff profiles

## Data Requirements

### Need to Build:

**1. MLB Baseline Table** (by pitch type)
```csv
PitchType, AvgVelo, StdVelo, AvgHorzBreak, StdHorzBreak, AvgIVB, StdIVB, AvgSpin, StdSpin
Fastball, 93.5, 2.1, -5.2, 3.4, 16.3, 2.8, 2250, 180
Slider, 85.1, 3.2, 4.8, 2.9, 1.2, 3.1, 2450, 220
...
```

**2. Stuff Calculation Module**
- `utils/stuff_grading.py`
- Functions for scoring, percentiles, grades

**3. UI Page**
- `pages/7_Stuff_Grader.py`
- Visualizations and tables

## Questions to Decide

### 1. Which pitch types to grade?

**Options:**
- A) All pitch types separately (FB, SL, CH, CB, etc.)
- B) Group similar pitches (Fastballs, Breaking, Offspeed)
- C) Focus on main 3 (FB, SL, CH)

**Recommendation:** Start with A (all types), group later if needed

### 2. How to weight components?

**Options:**
- A) Equal weight (33% velo, 33% movement, 33% spin)
- B) Velo-heavy (50% velo, 30% movement, 20% spin)
- C) Pitch-type specific (FB = velo, SL = movement)

**Recommendation:** C (customize by pitch type)

### 3. Scale to use?

**Options:**
- A) Stuff+ (100 = MLB average)
- B) 20-80 scouting scale
- C) Percentiles (0-100)
- D) Letter grades (A-F)

**Recommendation:** Show multiple (Stuff+, Grade, Percentile)

### 4. Include location/command?

**Options:**
- A) Pure stuff (no location)
- B) Separate "command" score
- C) Combined "pitching+" score

**Recommendation:** A for now, add B later

## Next Steps

1. **You decide:**
   - Which approach? (Recommend Hybrid)
   - Which scales to show?
   - Any specific features?

2. **I'll build:**
   - MLB baseline data
   - Scoring functions
   - UI page
   - Visualizations

3. **We'll iterate:**
   - Test with real pitchers
   - Validate against results
   - Refine weights/formulas

## References

**Industry Examples:**
- **Stuff+** (MLB Stuff metrics)
- **pitchingbot** Stuff models
- **Driveline** Pitch Design metrics
- **Statcast** Run Value models

**Key Concept:** Stuff is about **pitch characteristics**, not outcomes. A pitch can have great stuff but bad location (hung slider), or mediocre stuff but great command (Greg Maddux).

---

**Ready to build! What's your preference on approach and features?**
