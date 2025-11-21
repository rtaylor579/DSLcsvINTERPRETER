# MLB Pitcher Comparisons Feature

## Overview

The MLB Comps feature matches DSL pitchers to MLB pitchers with similar release mechanics, enabling:
- Identification of realistic development models
- Pitch arsenal planning based on successful MLB pitchers
- Benchmarking against proven mechanics
- Understanding potential career trajectories

## How It Works

### Matching Algorithm

**Euclidean Distance in 3D Space:**
```
Distance = √[(Ext₁-Ext₂)² + (RelX₁-RelX₂)² + (RelZ₁-RelZ₂)²]
```

Where:
- **Ext** = Extension (distance from rubber at release, feet)
- **RelX** = Release Side (horizontal position, feet)
- **RelZ** = Release Height (vertical position, feet)

All three dimensions are weighted equally. Lower distance = better match.

### Similarity Score

```
Similarity Score = 100% × (1 - Distance / Max_Distance_in_Dataset)
```

- **90-100%**: Excellent match (nearly identical mechanics)
- **75-89%**: Very good match (very similar)
- **60-74%**: Good match (similar overall profile)
- **<60%**: Fair match (some similarities, notable differences)

## Features

### Page 7: MLB Comps

**Individual Pitcher View:**
1. Select DSL pitcher from dropdown
2. View top 3 MLB comparisons ranked by similarity
3. Compare release points visually (3D scatter plot)
4. Compare pitch mix usage (bar charts)
5. Get development insights and recommendations

**Components:**

#### 1. Comp Cards
- Shows top 3 MLB pitchers with similar mechanics
- Color-coded by match quality (green/blue/orange/red)
- Displays similarity score and distance
- Lists release characteristics for each comp

#### 2. Release Point Comparison
- Interactive scatter plot (RelX vs RelZ)
- Marker size represents Extension
- DSL pitcher in red, MLB comps in blue
- Hover for detailed measurements

#### 3. Pitch Mix Comparison
- Side-by-side bar charts (DSL vs MLB)
- Tabbed view for each of top 3 comps
- Detailed percentage breakdown table
- Delta calculations showing differences

#### 4. Insights Panel
- Automatic analysis of pitch mix differences
- Suggestions for pitch development
- Flags for significant usage differences
- Context-aware recommendations

#### 5. Detailed Comparison Table
- All measurements in one table
- Delta columns showing differences
- Sortable and exportable

## Release Characteristics Explained

### Extension
**Definition:** Distance from pitching rubber at ball release (feet)

**Interpretation:**
- **High (6.5+ ft)**: Releases ball closer to plate, less reaction time for batter
- **Average (6.0-6.5 ft)**: Standard extension
- **Low (<6.0 ft)**: Releases ball further from plate, more time for batter

**Development:** Can be improved through stride length and body control

### RelX (Release Side)
**Definition:** Horizontal position at release from center of rubber (feet)

**Interpretation:**
- **Negative values**: Arm side for RHP, glove side for LHP
- **Positive values**: Glove side for RHP, arm side for LHP
- **Magnitude**: Distance from center (0 = directly over rubber)

**Typical Ranges:**
- **Over-the-top**: -2 to +2 feet
- **3/4 arm slot**: -5 to +5 feet
- **Low 3/4**: -10 to +10 feet
- **Sidearm**: -15 to +15 feet

### RelZ (Release Height)
**Definition:** Vertical position at release above ground (feet)

**Interpretation:**
- **High (6.5+ ft)**: Tall pitcher or high release point
- **Average (5.5-6.5 ft)**: Standard release height
- **Low (<5.5 ft)**: Shorter pitcher or low release point

**Typical by Height:**
- **6'4"+ pitcher**: 6.5-7.0 ft
- **6'0"-6'3" pitcher**: 6.0-6.5 ft
- **<6'0" pitcher**: 5.5-6.0 ft

## Use Cases

### 1. Arsenal Development
**Scenario:** DSL pitcher needs to develop a secondary pitch

**Workflow:**
1. Check DSL pitcher's MLB comps
2. Review comp's pitch mix percentages
3. Identify which secondaries are most used by comps
4. Prioritize developing those pitches

**Example:**
- DSL pitcher: 90% Fastball, 10% Slider
- MLB comp: 60% Fastball, 25% Slider, 15% Changeup
- **Recommendation**: Develop changeup, increase slider usage

### 2. Pitch Design Targets
**Scenario:** Determine realistic movement and velocity targets

**Workflow:**
1. Find DSL pitcher's closest MLB comp
2. Research comp's pitch characteristics (velocity, IVB, HB)
3. Set development goals based on comp's profiles
4. Design pitch grips and arm actions to match comp

**Example:**
- DSL pitcher matched to Chris Sale (similar low 3/4 slot)
- Study Sale's slider characteristics
- Aim for similar release slot and movement profile

### 3. Scouting & Evaluation
**Scenario:** Evaluate new DSL pitcher's potential

**Workflow:**
1. Run pitcher through MLB comp matching
2. Review quality of MLB comps (similarity scores)
3. Research comp careers and success rates
4. Project DSL pitcher's ceiling based on comps

**Example:**
- DSL pitcher matches 85%+ with successful MLB starters
- Suggests high upside with similar development path
- Flag for aggressive development investment

### 4. Mechanical Modeling
**Scenario:** Improve delivery efficiency and consistency

**Workflow:**
1. Identify MLB comps with excellent mechanics
2. Video analysis comparing DSL to MLB comp
3. Note key mechanical differences
4. Design drills to close mechanical gaps

**Example:**
- DSL pitcher has lower extension than comp
- Work on stride length and finish
- Target comp's extension as goal (e.g., 6.2 → 6.5 ft)

### 5. Pitch Sequencing Study
**Scenario:** Learn effective sequencing strategies

**Workflow:**
1. Match DSL pitcher to MLB comp
2. Study comp's pitch sequencing patterns
3. Analyze comp's approach to different hitters
4. Implement similar strategies in DSL games

**Example:**
- MLB comp uses slider heavily in two-strike counts
- Throws changeup to same-handed hitters
- Attacks opposite-handed hitters with fastball up

## Data Requirements

### Input Data

**DSL Pitchers (from pitches.csv):**
- Extension (feet)
- RelSide (feet)
- RelHeight (feet)
- TaggedPitchType
- Minimum 20-30 pitches recommended for stable averages

**MLB Reference (mlb_reference.csv):**
- player (name)
- Extension (feet)
- RelX (feet)
- RelZ (feet)
- 4Seam%, 2Seam%, Cutter%, Slider%, Sweeper%, Curve%, ChSplt% (usage percentages)

### Data Quality

**Critical for Matching:**
- Complete release data (Extension, RelX, RelZ) for all pitches
- Accurate TrackMan measurements
- Sufficient pitch sample size (30+ pitches ideal)

**Nice to Have:**
- Handedness (for filtering RHP to RHP, LHP to LHP)
- Additional MLB metrics (velocity, movement) for deeper comparison
- MLB pitcher roles (starter vs reliever)

## Technical Details

### Matching Process

1. **Calculate DSL Averages:**
   - Group pitches by PitcherID
   - Calculate mean Extension, RelSide, RelHeight
   - Require minimum pitch count (default: 20)

2. **Calculate Distances:**
   - For each MLB pitcher, compute Euclidean distance to DSL pitcher
   - Formula: `sqrt((E₁-E₂)² + (X₁-X₂)² + (Z₁-Z₂)²)`

3. **Rank Comps:**
   - Sort MLB pitchers by distance (ascending)
   - Select top N (default: 3)
   - Calculate similarity scores

4. **Parse Pitch Mix:**
   - Extract DSL pitcher's actual pitch usage from pitches
   - Parse MLB pitcher's pitch percentages from reference data
   - Map pitch types to common taxonomy

5. **Generate Insights:**
   - Compare pitch mixes
   - Flag significant differences (>20% difference)
   - Suggest pitch development priorities

### Performance

- **Computation Time:** <1 second for 24 DSL pitchers vs 628 MLB pitchers
- **Memory Usage:** Minimal (~5 MB for all calculations)
- **Scalability:** Can handle 100+ DSL pitchers and 1000+ MLB reference pitchers

### File Structure

```
C:\SmithMachine\
├── mlb_reference.csv                       # MLB pitcher reference data
├── dsl_pitching_dashboard/
│   ├── pages/
│   │   └── 7_MLB_Comps.py                 # Main comparison page
│   └── utils/
│       └── mlb_matching.py                 # Matching algorithms
└── MLB_COMPS_FEATURE.md                    # This documentation
```

## Limitations & Future Enhancements

### Current Limitations

1. **No Handedness Filter:** Doesn't distinguish RHP vs LHP yet
2. **Single Season Data:** MLB reference is snapshot, not multi-year
3. **No Role Filter:** Doesn't separate starters from relievers
4. **Pitch Mix Only:** No velocity or movement comparisons yet
5. **Equal Weighting:** All three dimensions weighted equally (may not be optimal)

### Planned Enhancements (Phase 2+)

**Phase 2:**
- Add handedness filtering (RHP to RHP only)
- Store best comp in roster.csv
- Team overview page showing all pitcher comps
- Export comp reports to PDF

**Phase 3:**
- Add velocity and movement data for MLB comps
- Compare DSL pitch characteristics to comp's profiles
- Advanced matching (weighted dimensions, age adjustments)
- Historical comp tracking (how comps evolved over time)

**Phase 4:**
- Video integration (link to MLB.com comp highlights)
- Pitch design templates based on comp
- Success prediction models based on comp matches
- Automated scouting reports with comp analysis

## Best Practices

### For Coaches

1. **Use comps as guides, not blueprints**
   - Every pitcher is unique
   - Comps suggest possibilities, not guarantees
   - Adapt comp strategies to individual strengths

2. **Consider multiple comps**
   - Don't rely on just #1 comp
   - Look for common themes across top 3-5
   - Diverse comps may suggest versatile potential

3. **Update regularly**
   - Rerun matching as pitcher develops
   - Release points may change with mechanical work
   - New comps may emerge as pitcher evolves

4. **Combine with other analysis**
   - Use alongside Pitch Movement page
   - Reference Pitch Deltas for arsenal balance
   - Consider player's physical tools and athleticism

### For Players

1. **Study your comps**
   - Watch video of comp pitchers
   - Note their pitch selection and sequencing
   - Understand why their approach works

2. **Set realistic goals**
   - Use comp's pitch mix as target
   - Don't try to copy everything at once
   - Focus on one pitch at a time

3. **Embrace your profile**
   - If comps are successful, trust the match
   - Don't fight your natural mechanics
   - Build arsenal that fits your slot

## Examples

### Example 1: Marine, Yansel

**DSL Characteristics:**
- Extension: 5.42 ft
- RelX: -1.73 ft
- RelZ: 5.55 ft
- Current Mix: 45.5% FB, 49.0% CH, 4.8% SL

**Potential MLB Comp Profile:**
- Similar extension and release point
- May match with changeup-heavy pitchers
- Look for comps with similar left-side release

**Development Priorities:**
1. Compare changeup usage to comp
2. Consider adding slider if comp uses it effectively
3. Study comp's fastball command patterns
4. Analyze comp's approach to RHH vs LHH

### Example 2: Reyes, Raudy

**DSL Characteristics:**
- Extension: 5.56 ft
- RelX: 1.81 ft
- RelZ: 6.21 ft
- Current Mix: 90.9% FB, 9.1% SL

**Potential Development Path:**
1. Find MLB comp with similar fastball-heavy approach
2. Check comp's secondary pitch (likely slider or changeup)
3. Work on developing comp's most-used secondary
4. Study comp's fastball locations and sequencing

## Support & Troubleshooting

### Common Issues

**Issue: "MLB reference data not found"**
- **Fix:** Ensure `mlb_reference.csv` is in `C:\SmithMachine\`
- **Check:** File path should be exactly `C:\SmithMachine\mlb_reference.csv`

**Issue: "No DSL pitchers with release data"**
- **Fix:** Ensure pitches.csv has Extension, RelSide, RelHeight columns
- **Verify:** Run `verify_data.py` to check data coverage

**Issue: "Poor match quality (all <60%)"**
- **Possible Causes:**
  - DSL pitcher has unusual release mechanics
  - Not enough MLB pitchers with similar profile
  - Data quality issues
- **Action:** Review pitcher's mechanics, may be unique profile

**Issue: "Pitch mix comparison shows no data"**
- **Fix:** Check that MLB reference has pitch% columns
- **Verify:** DSL pitcher has TaggedPitchType data

### Getting Help

For issues or feature requests:
1. Check TROUBLESHOOTING.md
2. Verify data files are present and formatted correctly
3. Review this documentation for methodology
4. Test with different DSL pitchers to isolate issue

## Conclusion

The MLB Comps feature provides data-driven guidance for pitcher development by connecting DSL pitchers to similar MLB pitchers. Use it as a tool for:
- Setting realistic development goals
- Identifying which pitches to prioritize
- Understanding career trajectories
- Learning from successful MLB mechanics

Remember: Comps suggest possibilities, not destinies. Every pitcher's journey is unique, but learning from similar successful pitchers provides a valuable roadmap.

---

**Version:** 1.0 (Phase 1)  
**Last Updated:** January 2025  
**Dependencies:** pandas, numpy, plotly, streamlit
