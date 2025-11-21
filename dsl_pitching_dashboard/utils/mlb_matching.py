"""
MLB Pitcher Matching Utilities

Matches DSL pitchers to MLB pitchers based on release point characteristics
using Euclidean distance in 3D space (Extension, RelX, RelZ).
"""
import pandas as pd
import numpy as np


def calculate_distance(ext1, relx1, relz1, ext2, relx2, relz2):
    """
    Calculate Euclidean distance between two release points in 3D space.
    
    Args:
        ext1, relx1, relz1: First pitcher's release characteristics
        ext2, relx2, relz2: Second pitcher's release characteristics
    
    Returns:
        float: Euclidean distance
    """
    return np.sqrt((ext1 - ext2)**2 + (relx1 - relx2)**2 + (relz1 - relz2)**2)


def calculate_release_point_distance(relx1, relz1, relx2, relz2):
    """
    Calculate distance based ONLY on release point (RelX, RelZ).
    This focuses on arm slot similarity, ignoring extension.
    
    Args:
        relx1, relz1: First pitcher's release point
        relx2, relz2: Second pitcher's release point
    
    Returns:
        float: 2D Euclidean distance
    """
    return np.sqrt((relx1 - relx2)**2 + (relz1 - relz2)**2)


def calculate_dsl_pitcher_averages(pitches_df, roster_df=None):
    """
    Calculate average release characteristics for each DSL pitcher.
    
    IMPORTANT: DSL RelSide signs are INVERTED from MLB convention.
    - DSL RHP have POSITIVE RelSide (should be negative)
    - DSL LHP have NEGATIVE RelSide (should be positive)
    We flip the sign to match MLB convention.
    
    Args:
        pitches_df: DataFrame with pitch-level data
        roster_df: Optional DataFrame with roster data (not used for handedness)
    
    Returns:
        DataFrame with columns: PitcherID, PitcherName, AvgExtension, AvgRelX, AvgRelZ, Pitches, Throws
    """
    # Filter to pitches with complete release data
    valid_pitches = pitches_df[
        (pitches_df['Extension'].notna()) & 
        (pitches_df['RelSide'].notna()) & 
        (pitches_df['RelHeight'].notna())
    ].copy()
    
    # Convert to numeric
    valid_pitches['Extension'] = pd.to_numeric(valid_pitches['Extension'], errors='coerce')
    valid_pitches['RelSide'] = pd.to_numeric(valid_pitches['RelSide'], errors='coerce')
    valid_pitches['RelHeight'] = pd.to_numeric(valid_pitches['RelHeight'], errors='coerce')
    
    # FLIP RELSIDE SIGN to match MLB convention
    # DSL has inverted signs compared to MLB
    valid_pitches['RelSide'] = valid_pitches['RelSide'] * -1
    
    # Group by pitcher and calculate averages
    pitcher_avgs = valid_pitches.groupby(['PitcherID', 'PitcherName']).agg(
        AvgExtension=('Extension', 'mean'),
        AvgRelX=('RelSide', 'mean'),  # Now corrected with flipped sign
        AvgRelZ=('RelHeight', 'mean'),
        Pitches=('Extension', 'size')  # Count using any column
    ).reset_index()
    
    # Get handedness from PitcherThrows column (directly from TrackMan data)
    if 'PitcherThrows' in pitches_df.columns:
        # Get the most common value for each pitcher (should be consistent)
        throws_map = pitches_df.groupby('PitcherID')['PitcherThrows'].agg(
            lambda x: x.mode()[0] if not x.mode().empty else None
        )
        pitcher_avgs = pitcher_avgs.merge(
            throws_map.rename('Throws'),
            left_on='PitcherID',
            right_index=True,
            how='left'
        )
    else:
        # Fallback: infer from RelSide if PitcherThrows not available
        pitcher_avgs['Throws'] = pitcher_avgs['AvgRelX'].apply(
            lambda x: 'Right' if x < 0 else 'Left'
        )
    
    return pitcher_avgs


def calculate_pitch_mix(pitches_df, pitcher_id):
    """
    Calculate pitch mix percentages for a given pitcher.
    
    Args:
        pitches_df: DataFrame with pitch-level data
        pitcher_id: ID of the pitcher
    
    Returns:
        dict: Pitch type percentages
    """
    pitcher_pitches = pitches_df[pitches_df['PitcherID'] == pitcher_id]
    total = len(pitcher_pitches)
    
    if total == 0:
        return {}
    
    pitch_counts = pitcher_pitches['TaggedPitchType'].value_counts()
    pitch_mix = {pitch_type: (count / total * 100) for pitch_type, count in pitch_counts.items()}
    
    return pitch_mix


def infer_handedness_from_relx(relx_value):
    """
    Infer pitcher handedness from RelX value.
    DEPRECATED: Now using explicit Hand column from MLB reference.
    Kept for backward compatibility.
    
    Args:
        relx_value: Release side value (negative=RHP, positive=LHP)
    
    Returns:
        'Right' or 'Left'
    """
    try:
        relx_float = float(relx_value)
        return 'Right' if relx_float < 0 else 'Left'
    except (ValueError, TypeError):
        return None


def normalize_handedness(hand_value):
    """
    Normalize handedness to 'Right' or 'Left'.
    
    Args:
        hand_value: Can be 'R', 'L', 'Right', 'Left', 'RHP', 'LHP', etc.
    
    Returns:
        'Right' or 'Left'
    """
    if pd.isna(hand_value):
        return None
    
    hand_str = str(hand_value).strip().upper()
    
    if hand_str in ['R', 'RHP', 'RIGHT']:
        return 'Right'
    elif hand_str in ['L', 'LHP', 'LEFT']:
        return 'Left'
    else:
        return None


def find_closest_mlb_comps(dsl_ext, dsl_relx, dsl_relz, dsl_pitcher_name, dsl_throws, mlb_reference_df, top_n=3):
    """
    Find the closest MLB pitcher comparisons for a DSL pitcher.
    
    Args:
        dsl_ext: DSL pitcher's average extension
        dsl_relx: DSL pitcher's average release side
        dsl_relz: DSL pitcher's average release height
        dsl_pitcher_name: Name of DSL pitcher (for debugging/display)
        mlb_reference_df: DataFrame with MLB reference data
        top_n: Number of top comps to return
    
    Returns:
        DataFrame with top N MLB comps sorted by distance
    """
    
    # Prepare MLB data
    mlb_df = mlb_reference_df.copy()
    mlb_df['Extension'] = pd.to_numeric(mlb_df['Extension'], errors='coerce')
    mlb_df['RelX'] = pd.to_numeric(mlb_df['RelX'], errors='coerce')
    mlb_df['RelZ'] = pd.to_numeric(mlb_df['RelZ'], errors='coerce')
    
    # CRITICAL: Convert MLB data from INCHES to FEET
    # MLB reference has RelX and RelZ in inches, DSL has them in feet
    mlb_df['RelX_feet'] = mlb_df['RelX'] / 12.0
    mlb_df['RelZ_feet'] = mlb_df['RelZ'] / 12.0
    
    # Get MLB pitcher handedness from explicit Hand column (R/L)
    # Normalize to 'Right'/'Left' to match DSL format
    if 'Hand' in mlb_df.columns:
        mlb_df['Throws'] = mlb_df['Hand'].apply(normalize_handedness)
    elif 'Throws' in mlb_df.columns:
        mlb_df['Throws'] = mlb_df['Throws'].apply(normalize_handedness)
    else:
        # Fallback: infer from RelX (deprecated)
        mlb_df['Throws'] = mlb_df['RelX'].apply(infer_handedness_from_relx)
    
    # Remove any rows with missing data
    mlb_df = mlb_df.dropna(subset=['Extension', 'RelX_feet', 'RelZ_feet'])
    
    # FILTER BY HANDEDNESS - Only match same-handed pitchers
    if pd.notna(dsl_throws) and dsl_throws in ['Right', 'Left']:
        mlb_df = mlb_df[mlb_df['Throws'] == dsl_throws]
        
        # If no matches for this handedness, fall back to all pitchers
        if len(mlb_df) == 0:
            mlb_df = mlb_reference_df.copy()
            mlb_df['Extension'] = pd.to_numeric(mlb_df['Extension'], errors='coerce')
            mlb_df['RelX'] = pd.to_numeric(mlb_df['RelX'], errors='coerce')
            mlb_df['RelZ'] = pd.to_numeric(mlb_df['RelZ'], errors='coerce')
            mlb_df['RelX_feet'] = mlb_df['RelX'] / 12.0
            mlb_df['RelZ_feet'] = mlb_df['RelZ'] / 12.0
            if 'Hand' in mlb_df.columns:
                mlb_df['Throws'] = mlb_df['Hand'].apply(normalize_handedness)
            mlb_df = mlb_df.dropna(subset=['Extension', 'RelX_feet', 'RelZ_feet'])
    
    # PRIMARY SORT: Calculate release point distance (RelX, RelZ only)
    # This focuses on arm slot similarity
    mlb_df['ReleasePointDistance'] = mlb_df.apply(
        lambda row: calculate_release_point_distance(
            dsl_relx, dsl_relz,
            row['RelX_feet'], row['RelZ_feet']
        ),
        axis=1
    )
    
    # SECONDARY SORT: Extension difference (as tiebreaker)
    mlb_df['ExtensionDiff'] = abs(mlb_df['Extension'] - dsl_ext)
    
    # COMBINED SCORE: Primarily release point, then extension as tiebreaker
    # Sort by release point distance first, then by extension difference
    mlb_df = mlb_df.sort_values(['ReleasePointDistance', 'ExtensionDiff'])
    
    # Get top N
    closest_comps = mlb_df.head(top_n).copy()
    
    # Calculate similarity score based on release point distance
    max_rp_distance = mlb_df['ReleasePointDistance'].max()
    closest_comps['SimilarityScore'] = 100 * (1 - closest_comps['ReleasePointDistance'] / max_rp_distance)
    
    # Also calculate the full 3D distance for reference
    closest_comps['Distance3D'] = closest_comps.apply(
        lambda row: calculate_distance(
            dsl_ext, dsl_relx, dsl_relz,
            row['Extension'], row['RelX_feet'], row['RelZ_feet']
        ),
        axis=1
    )
    
    # Rename for display clarity
    closest_comps['Distance'] = closest_comps['ReleasePointDistance']
    
    # Keep RelX_feet and RelZ_feet for visualizations
    # (Don't drop them - they're useful for charts)
    
    return closest_comps


def parse_mlb_pitch_mix(mlb_row):
    """
    Parse MLB pitch mix percentages into a dictionary.
    
    Args:
        mlb_row: Series with MLB pitcher data
    
    Returns:
        dict: Pitch type to percentage mapping
    """
    pitch_mix = {}
    
    # Map MLB pitch types to standard names
    pitch_type_mapping = {
        '4Seam%': 'Fastball',
        '2Seam%': 'Sinker',
        'Cutter%': 'Cutter',
        'Slider%': 'Slider',
        'Sweeper%': 'Sweeper',
        'Curve%': 'Curveball',
        'ChSplt%': 'ChangeUp'
    }
    
    for mlb_col, standard_name in pitch_type_mapping.items():
        if mlb_col in mlb_row:
            # Parse percentage string (e.g., "45.3%" -> 45.3)
            pct_str = str(mlb_row[mlb_col]).replace('%', '').strip()
            try:
                pct_value = float(pct_str)
                if pct_value > 0:
                    pitch_mix[standard_name] = pct_value
            except ValueError:
                continue
    
    return pitch_mix


def compare_pitch_mixes(dsl_mix, mlb_mix):
    """
    Compare DSL and MLB pitch mixes.
    
    Args:
        dsl_mix: dict of DSL pitch percentages
        mlb_mix: dict of MLB pitch percentages
    
    Returns:
        DataFrame with comparison data
    """
    # Get all pitch types from both
    all_pitch_types = set(list(dsl_mix.keys()) + list(mlb_mix.keys()))
    
    comparison = []
    for pitch_type in sorted(all_pitch_types):
        comparison.append({
            'PitchType': pitch_type,
            'DSL%': dsl_mix.get(pitch_type, 0.0),
            'MLB%': mlb_mix.get(pitch_type, 0.0),
            'Difference': dsl_mix.get(pitch_type, 0.0) - mlb_mix.get(pitch_type, 0.0)
        })
    
    return pd.DataFrame(comparison)


def get_comp_insights(dsl_mix, mlb_mix, mlb_pitcher_name):
    """
    Generate insights from pitch mix comparison.
    
    Args:
        dsl_mix: dict of DSL pitch percentages
        mlb_mix: dict of MLB pitch percentages
        mlb_pitcher_name: Name of MLB comp
    
    Returns:
        list: List of insight strings
    """
    insights = []
    
    # Check for pitches MLB uses that DSL doesn't
    mlb_only = set(mlb_mix.keys()) - set(dsl_mix.keys())
    if mlb_only:
        for pitch in mlb_only:
            if mlb_mix[pitch] > 10:  # Only mention if significant usage
                insights.append(f"💡 {mlb_pitcher_name} uses {pitch} ({mlb_mix[pitch]:.1f}%) - consider developing this pitch")
    
    # Check for pitches DSL uses that MLB doesn't
    dsl_only = set(dsl_mix.keys()) - set(mlb_mix.keys())
    if dsl_only:
        for pitch in dsl_only:
            if dsl_mix[pitch] > 10:
                insights.append(f"📊 You use {pitch} ({dsl_mix[pitch]:.1f}%) more than {mlb_pitcher_name}")
    
    # Check for significant differences in shared pitches
    shared_pitches = set(dsl_mix.keys()) & set(mlb_mix.keys())
    for pitch in shared_pitches:
        diff = dsl_mix[pitch] - mlb_mix[pitch]
        if abs(diff) > 20:  # Significant difference
            if diff > 0:
                insights.append(f"⚠️ You throw {pitch} {diff:.1f}% more than {mlb_pitcher_name}")
            else:
                insights.append(f"⚠️ You throw {pitch} {abs(diff):.1f}% less than {mlb_pitcher_name}")
    
    if not insights:
        insights.append(f"✅ Your pitch mix is similar to {mlb_pitcher_name}'s")
    
    return insights
