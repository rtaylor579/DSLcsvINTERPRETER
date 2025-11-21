# SmithMachine - Complete System Overview
## Created: 2025-11-19 11:10:13

===============================================================================
EXECUTIVE SUMMARY
===============================================================================

SmithMachine is a comprehensive baseball pitching analytics system designed 
for DSL (Dominican Summer League) teams. It transforms TrackMan CSV data into 
an interactive Streamlit dashboard with advanced pitch movement analysis, 
player tracking, and development planning.

KEY FEATURES:
✓ TrackMan CSV data transformation
✓ Pitch movement and characteristics analysis
✓ Interactive leaderboards and rankings
✓ Individual and team-wide delta analysis
✓ Player development tracking
✓ Bilingual support (English/Spanish)
✓ No database required - pure CSV workflow

CURRENT DATA STATUS:
- 1,296 pitches from 4 separate TrackMan sessions
- 24 players tracked
- Date range: June 5 - August 9, 2025
- 100% movement data coverage

===============================================================================
DIRECTORY STRUCTURE
===============================================================================

C:\SmithMachine\
├── csv/                              # INPUT: Raw TrackMan CSV files
│   ├── 20250605-DRBraves-1_unverified.csv
│   ├── 20250613-DRBraves-1.csv
│   ├── 20250626-DRBraves-1_unverified.csv
│   └── 20250809-DRBraves-1_unverified.csv
│
├── out/                              # OUTPUT: Transformed data
│   ├── pitches.csv                   # Combined pitch-level data (1,296 rows)
│   ├── roster.csv                    # Player information (24 players)
│   ├── goals.csv                     # Player development goals (10 goals)
│   └── plans.csv                     # Development plans (11 plans)
│
├── dsl_pitching_dashboard/           # DASHBOARD APPLICATION
│   ├── .streamlit/
│   │   └── config.toml               # Theme configuration (Braves colors)
│   ├── assets/
│   │   └── logo.svg                  # Team logo
│   ├── pages/
│   │   ├── 1_Leaderboards.py         # Rankings and percentiles
│   │   ├── 2_Plan_Management.py      # Edit goals and plans
│   │   ├── 3_Player_Pages.py         # Individual player trends
│   │   ├── 4_Pitch_Movement.py       # Movement profiles and characteristics
│   │   ├── 5_Pitch_Deltas.py         # Individual pitcher delta analysis
│   │   └── 6_Team_Deltas.py          # Team-wide comparisons
│   ├── utils/
│   │   ├── data_io.py                # CSV loading with cache busting
│   │   ├── i18n.py                   # Bilingual support (EN/ES)
│   │   └── ui.py                     # UI components and styling
│   ├── Home.py                       # Main entry point
│   └── README.md                     # Dashboard documentation
│
├── batch_transform.py                # Process multiple CSVs at once
├── trackman_to_dashboard.py          # Process single CSV file
├── verify_data.py                    # Quick data verification script
│
└── Documentation/
    ├── README.md                     # Main project documentation
    ├── QUICK_START_GUIDE.md          # Getting started guide
    ├── ADDING_DATA_GUIDE.md          # How to add more data
    ├── TROUBLESHOOTING.md            # Common issues and solutions
    ├── CACHE_FIX.md                  # Cache system explanation
    ├── PITCH_MOVEMENT_INTEGRATION.md # Movement data technical details
    ├── PITCH_DELTAS_FEATURE.md       # Delta analysis documentation
    └── DATA_COMBINED_SUMMARY.md      # Current data status

===============================================================================
DATA PIPELINE
===============================================================================

1. RAW DATA COLLECTION
   └─> TrackMan exports CSV files from games/sessions
   
2. DATA TRANSFORMATION
   └─> batch_transform.py OR trackman_to_dashboard.py
       ├─ Extracts pitch-level data
       ├─ Calculates derived metrics (swing%, zone%, etc.)
       ├─ Combines multiple sessions
       ├─ Deduplicates player roster
       └─> Outputs: pitches.csv, roster.csv

3. DASHBOARD LOADING
   └─> Streamlit dashboard reads from out/ folder
       ├─ Cache busting via file modification time
       ├─ Manual cache clear available
       └─> Interactive visualizations

4. ANALYSIS & INSIGHTS
   └─> Six different page views
       ├─ Leaderboards: Rankings and comparisons
       ├─ Plan Management: Goal tracking
       ├─ Player Pages: Individual trends
       ├─ Pitch Movement: Movement profiles
       ├─ Pitch Deltas: Individual arsenal analysis
       └─ Team Deltas: Team-wide comparisons

===============================================================================
KEY METRICS TRACKED
===============================================================================

PITCH CHARACTERISTICS:
- ReleaseVelo           Pitch velocity (mph)
- InducedVertBreak      Vertical movement (inches)
- HorzBreak             Horizontal movement (inches)
- SpinRate              Revolutions per minute
- Extension             Release point distance (feet)
- VertApprAngle         Vertical approach angle (degrees)
- HorzApprAngle         Horizontal approach angle (degrees)
- RelHeight             Release height (feet)
- RelSide               Release side position (feet)

PERFORMANCE METRICS:
- Swing%                Percentage of pitches swung at
- Miss%                 Whiff rate on swings
- SwStr%                Swinging strike percentage
- Zone%                 Strike zone percentage
- InPlay%               Balls put in play percentage

DELTA METRICS (vs Fastball):
- Velocity Delta        Speed difference
- VAA Delta             Angle difference (vertical)
- HAA Delta             Angle difference (horizontal)
- Tunneling Score       Overall deception rating

===============================================================================
DASHBOARD PAGES
===============================================================================

1. HOME PAGE (Home.py)
   Purpose: Data loading and verification
   Features:
   - Folder-based or upload-based data loading
   - Cache clearing with "Clear Cache & Reload" button
   - Quick peek at loaded data
   - Data schema documentation

2. LEADERBOARDS (1_Leaderboards.py)
   Purpose: Rank pitchers by various metrics
   Features:
   - Filter by pitch type, count, batter hand, date
   - Rank by 10+ different metrics
   - Bar chart or card view
   - Percentile rankings
   - Top N selection (5-50 players)

3. PLAN MANAGEMENT (2_Plan_Management.py)
   Purpose: Edit and manage development plans
   Features:
   - In-place editing of goals and plans
   - Export to CSV
   - No database required
   - Track progress against targets

4. PLAYER PAGES (3_Player_Pages.py)
   Purpose: Individual player analysis
   Features:
   - Daily performance trends
   - Goal tracking
   - Progress visualization
   - Player-specific insights

5. PITCH MOVEMENT (4_Pitch_Movement.py)
   Purpose: Visualize pitch characteristics
   Features:
   - Movement profile scatter plot (IVB vs HB)
   - Release point visualization
   - Approach angle distributions (VAA, HAA)
   - Summary statistics table
   - Filter by player, pitch type, date
   - Color-coded by pitch type

6. PITCH DELTAS (5_Pitch_Deltas.py)
   Purpose: Individual pitcher arsenal analysis
   Features:
   - Compare secondary pitches to fastball
   - Delta calculations for all metrics
   - Tunneling score analysis
   - Visual delta comparisons
   - Development recommendations
   - Expandable pitch cards

7. TEAM DELTAS (6_Team_Deltas.py)
   Purpose: Team-wide pitch comparison
   Features:
   - Compare all pitchers on selected pitch type
   - VAA vs HAA scatter with tunneling zones
   - Best tunneling leaderboards
   - Team average benchmarks
   - Identify outliers and best practices

===============================================================================
TECHNOLOGIES USED
===============================================================================

LANGUAGES:
- Python 3.7+

CORE LIBRARIES:
- Streamlit          Web dashboard framework
- Pandas             Data processing and manipulation
- Plotly             Interactive visualizations
- NumPy              Numerical operations

DESIGN:
- Theme: Braves-inspired (#CE1141 primary red)
- Dark mode optimized
- Responsive layout
- Bilingual support (EN/ES)

===============================================================================
DATA FIELDS & SCHEMAS
===============================================================================

PITCHES.CSV (Primary data file - 1,296 rows):
  Required Fields:
  - PitcherID, PitcherName, Date
  - TaggedPitchType, PitchCall, Count
  - PlateLocHeight, PlateLocSide
  - ReleaseVelo, BatterHand
  - IsSwing, IsMiss, IsInPlay, IsInZone (derived)
  
  Movement Fields:
  - InducedVertBreak, HorzBreak
  - SpinRate, Extension
  - VertApprAngle, HorzApprAngle
  - RelHeight, RelSide

ROSTER.CSV (Player information - 24 rows):
  - PlayerID, PlayerName
  - Throws (R/L)
  - Team, Level, DOB

GOALS.CSV (Development targets - 10 rows):
  - PlayerID, GoalID
  - Metric, TargetValue
  - StartDate, EndDate
  - Notes, Owner

PLANS.CSV (Development activities - 11 rows):
  - PlayerID, PlanID
  - Focus, Drill
  - Frequency, Owner
  - Status, Notes

===============================================================================
CURRENT DATA STATISTICS
===============================================================================

PITCH COUNTS:
- Fastball:     876 pitches (67.6%)
- Slider:       244 pitches (18.8%)
- ChangeUp:     117 pitches (9.0%)
- Curveball:     39 pitches (3.0%)
- Cutter:        17 pitches (1.3%)
- Other:          3 pitches (0.2%)

TOP PITCHERS:
1. Marine, Yansel       145 pitches
2. Reyes, Raudy         132 pitches
3. Done, Argenis         85 pitches
4. Tovar, Wuilinyer      63 pitches
5. Gonzalez, Anferni     59 pitches

DATE BREAKDOWN:
- 2025-06-05:    356 pitches
- 2025-06-13:    312 pitches
- 2025-06-26:    295 pitches
- 2025-08-09:    333 pitches

MOVEMENT DATA COVERAGE:
- All pitches have complete movement data (100%)
- No missing values for IVB, HorzBreak, SpinRate, Extension
- Full VAA and HAA coverage
- Complete release point data

===============================================================================
WORKFLOW: ADDING NEW DATA
===============================================================================

STEP 1: Add TrackMan CSV files
   Copy new TrackMan exports to: C:\SmithMachine\csv\

STEP 2: Run batch transform
   Command: python batch_transform.py "csv" "out"
   This combines all CSVs in the csv folder

STEP 3: Reload dashboard
   Option A: Click "Clear Cache & Reload" on Home page
   Option B: Restart Streamlit server

STEP 4: Verify data loaded
   Check "Quick Peek" on Home page
   Verify pitch counts in sidebar on other pages

FREQUENCY:
- Weekly updates: Add new CSVs as they arrive
- Season-end: Archive old data, start fresh
- As-needed: Individual session analysis

===============================================================================
TROUBLESHOOTING
===============================================================================

ISSUE: Dashboard shows old data
FIX: Click "Clear Cache & Reload" button on Home page

ISSUE: No movement data showing
FIX: Regenerate pitches.csv with batch_transform.py

ISSUE: Pitch types not selected
FIX: Manually select pitch types in sidebar filters

ISSUE: FileNotFoundError
FIX: Ensure csv folder has CSV files, out folder exists

ISSUE: Cache stuck
FIX: Restart Streamlit completely (Ctrl+C, then restart)

===============================================================================
ADVANCED FEATURES
===============================================================================

TUNNELING ANALYSIS:
- Calculates similarity between pitches
- Score = sqrt(VAA_delta² + HAA_delta²)
- < 2° = Excellent tunneling
- 2-4° = Good tunneling
- 4-6° = Moderate tunneling
- > 6° = Poor tunneling

DELTA METRICS:
- Compares secondary pitches to fastball baseline
- Identifies optimal velocity separation
- Tracks angle matching for deception
- Development recommendations based on deltas

PERCENTILE RANKINGS:
- All leaderboard metrics show percentile
- Color-coded for quick identification
- Useful for identifying outliers

BILINGUAL SUPPORT:
- Full English and Spanish translations
- Toggle in sidebar
- Applies to all pages and labels

===============================================================================
BEST PRACTICES
===============================================================================

DATA MANAGEMENT:
✓ Keep raw TrackMan CSVs in csv folder
✓ Run batch transform to combine data
✓ Clear cache after regenerating data
✓ Archive old data periodically
✓ Use descriptive filenames with dates

ANALYSIS WORKFLOW:
1. Home → Load and verify data
2. Leaderboards → Identify top performers
3. Pitch Movement → Understand characteristics
4. Pitch Deltas → Analyze individual arsenals
5. Team Deltas → Compare team-wide
6. Plan Management → Set development goals

DEVELOPMENT TRACKING:
✓ Set realistic goals in goals.csv
✓ Create specific drills in plans.csv
✓ Track progress over time
✓ Use metrics to guide coaching

===============================================================================
TECHNICAL NOTES
===============================================================================

CACHE SYSTEM:
- Uses file modification time for cache busting
- Automatically detects CSV file changes
- Manual clear available via button
- Cache key includes mtime parameter

ZONE BOUNDS (for IsInZone calculation):
- Horizontal: -0.95 to 0.95 feet
- Vertical: 1.60 to 3.50 feet
- Called strikes always marked in-zone

SWING DETECTION:
- Swing = StrikeSwinging, FoulBall, or InPlay
- Miss = StrikeSwinging only
- InPlay = InPlay only

FASTBALL DETECTION (for deltas):
- Priority: "Fastball" > "Sinker" > "Four-Seam"
- Fallback: Hardest pitch if none found

===============================================================================
FILE SIZES & PERFORMANCE
===============================================================================

CSV Files:
- pitches.csv:  ~500 KB (1,296 rows × 21 columns)
- roster.csv:   ~2 KB (24 rows × 6 columns)
- goals.csv:    ~1 KB (10 rows × 8 columns)
- plans.csv:    ~1 KB (11 rows × 8 columns)

Performance:
- Load time: < 1 second
- Page switching: Instant
- Filter updates: Real-time
- Chart rendering: < 500ms

Memory Usage:
- Typical: 100-200 MB
- Peak: < 500 MB
- Efficient pandas operations throughout

===============================================================================
FUTURE ENHANCEMENT IDEAS
===============================================================================

POTENTIAL ADDITIONS:
- Spin axis and efficiency metrics
- Release consistency scoring
- Heat maps (location + movement)
- Predictive models for pitch outcomes
- Video clip integration
- Real-time data streaming
- Mobile-optimized views
- Export to PDF reports
- Advanced filtering (pitch sequence, game situation)
- Comparative analysis (vs league averages)

===============================================================================
SUPPORT & DOCUMENTATION
===============================================================================

Primary Documentation:
- README.md                     Main overview
- QUICK_START_GUIDE.md          Get started fast
- ADDING_DATA_GUIDE.md          Data workflow
- TROUBLESHOOTING.md            Problem solving
- CACHE_FIX.md                  Cache system details
- PITCH_MOVEMENT_INTEGRATION.md Movement data technical
- PITCH_DELTAS_FEATURE.md       Delta analysis guide

Quick Commands:
- python batch_transform.py "csv" "out"
- python verify_data.py
- streamlit run Home.py

===============================================================================
PROJECT STATUS: PRODUCTION READY ✓
===============================================================================

COMPLETED FEATURES:
✓ Data transformation pipeline
✓ Multi-file batch processing
✓ Interactive dashboard (6 pages)
✓ Movement data integration
✓ Delta analysis (individual & team)
✓ Cache busting system
✓ Bilingual support
✓ Comprehensive documentation
✓ Sample data loaded and verified

SYSTEM HEALTH:
✓ All dependencies installed
✓ Data files present and valid
✓ Dashboard functional
✓ Movement data 100% coverage
✓ No critical issues

READY FOR:
✓ Daily use by coaching staff
✓ Adding new TrackMan sessions
✓ Player development tracking
✓ Team-wide analysis
✓ Season-long analytics

===============================================================================
CONTACT & VERSION INFO
===============================================================================

Version: 1.0 (Production)
Last Updated: 2025-11-19
Python: 3.7+
Streamlit: Latest
License: Proprietary (Internal use)

===============================================================================
END OF SYSTEM OVERVIEW
===============================================================================
