"""
Pitch Laboratory - Empirical outcome prediction engine

Generates lookup tables based on actual DSL pitch outcomes, binned by characteristics.
Allows "what-if" analysis: "What would happen if I added 2 mph?"
"""

import pandas as pd
import numpy as np
from pathlib import Path


def create_velocity_bins(pitch_type, handedness=None):
    """
    Create velocity bins (2 mph increments for better sample sizes).
    
    Args:
        pitch_type: 'Fastball', 'Slider', 'Changeup', 'Curveball', etc.
        handedness: Optional 'R' or 'L' (currently not used, but could customize)
    
    Returns:
        list: Bin edges for pd.cut()
    """
    # Using 2 mph bins for better sample sizes
    bins = {
        'Fastball': list(range(82, 100, 2)),  # 82-84, 84-86, ..., 98-100
        'Sinker': list(range(82, 98, 2)),
        'Cutter': list(range(80, 96, 2)),
        'Slider': list(range(74, 92, 2)),  # 74-76, 76-78, ..., 90-92
        'Sweeper': list(range(76, 92, 2)),
        'Changeup': list(range(72, 90, 2)),  # 72-74, 74-76, ..., 88-90
        'ChangeUp': list(range(72, 90, 2)),  # Handle both spellings
        'Splitter': list(range(76, 92, 2)),
        'Curveball': list(range(66, 84, 2)),  # 66-68, 68-70, ..., 82-84
    }
    
    return bins.get(pitch_type, list(range(70, 100, 2)))  # Default wide range


def create_movement_bins(metric='ivb'):
    """
    Create movement bins (3 inch increments for better sample sizes).
    
    Args:
        metric: 'ivb' for induced vert break, 'hb' for horiz break
    
    Returns:
        list: Bin edges
    """
    if metric == 'ivb':
        # Wide range for all pitch types: -9 to 24 inches (3" bins)
        return list(range(-9, 27, 3))  # -9--6, -6--3, ..., 21-24, 24+
    elif metric == 'hb':
        # Symmetric for both sides: -24 to 24 inches (3" bins)
        return list(range(-24, 27, 3))  # -24--21, -21--18, ..., 21-24, 24+
    else:
        return list(range(-21, 24, 3))


def create_angle_bins(metric='vaa'):
    """
    Create approach angle bins (2 degree increments for better samples).
    
    Args:
        metric: 'vaa' (2 degree) or 'haa' (2 degree)
    
    Returns:
        list: Bin edges
    """
    if metric == 'vaa':
        # VAA typically ranges from -10 to 0 degrees (2 degree bins)
        return list(range(-10, 2, 2))  # -10--8, -8--6, ..., -2-0, 0+
    elif metric == 'haa':
        # HAA varies more: -6 to 6 degrees (2 degree bins)
        return list(range(-6, 8, 2))  # -6--4, -4--2, ..., 4-6, 6+
    else:
        return list(range(-10, 2, 2))


def create_extension_bins():
    """
    Create extension bins (0.5 feet increments for better samples).
    
    Returns:
        list: Bin edges
    """
    # Typical range: 4.5 to 7.5 feet (0.5 ft bins)
    return [4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0]


def bin_pitch_data(pitches_df, pitch_type, handedness):
    """
    Bin pitch characteristics for a specific pitch type and handedness.
    
    Args:
        pitches_df: DataFrame with all pitches
        pitch_type: Specific pitch type to filter
        handedness: 'R' or 'L'
    
    Returns:
        DataFrame: Binned pitch data
    """
    # Filter to specific pitch type and handedness
    df = pitches_df[
        (pitches_df['TaggedPitchType'] == pitch_type) &
        (pitches_df['PitcherThrows'] == handedness)
    ].copy()
    
    if len(df) == 0:
        return pd.DataFrame()
    
    # Convert to numeric
    numeric_cols = ['ReleaseVelo', 'InducedVertBreak', 'HorzBreak', 
                    'VertApprAngle', 'HorzApprAngle', 'Extension']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Create bins
    velo_bins = create_velocity_bins(pitch_type, handedness)
    ivb_bins = create_movement_bins('ivb')
    hb_bins = create_movement_bins('hb')
    vaa_bins = create_angle_bins('vaa')
    haa_bins = create_angle_bins('haa')
    ext_bins = create_extension_bins()
    
    # Apply binning
    df['VeloBin'] = pd.cut(df['ReleaseVelo'], bins=velo_bins, right=False)
    df['IVB_Bin'] = pd.cut(df['InducedVertBreak'], bins=ivb_bins, right=False)
    df['HB_Bin'] = pd.cut(df['HorzBreak'], bins=hb_bins, right=False)
    df['VAA_Bin'] = pd.cut(df['VertApprAngle'], bins=vaa_bins, right=False)
    df['HAA_Bin'] = pd.cut(df['HorzApprAngle'], bins=haa_bins, right=False)
    df['Ext_Bin'] = pd.cut(df['Extension'], bins=ext_bins, right=False)
    
    return df


def calculate_outcome_metrics(group_df):
    """
    Calculate outcome metrics for a group of pitches.
    
    Args:
        group_df: DataFrame of pitches in a bin
    
    Returns:
        dict: Outcome metrics
    """
    n_pitches = len(group_df)
    
    # Convert outcome columns to numeric
    is_miss = pd.to_numeric(group_df['IsMiss'], errors='coerce')
    is_swing = pd.to_numeric(group_df['IsSwing'], errors='coerce')
    is_in_zone = pd.to_numeric(group_df['IsInZone'], errors='coerce')
    
    # Calculate metrics
    miss_rate = is_miss.mean() * 100 if not is_miss.isna().all() else 0
    swing_rate = is_swing.mean() * 100 if not is_swing.isna().all() else 0
    zone_rate = is_in_zone.mean() * 100 if not is_in_zone.isna().all() else 0
    
    # Whiff rate = Miss% among swings
    swings = group_df[is_swing == 1]
    if len(swings) > 0:
        whiff_rate = (pd.to_numeric(swings['IsMiss'], errors='coerce').mean() * 100)
    else:
        whiff_rate = 0
    
    # Chase rate = Swing% among pitches outside zone
    out_zone = group_df[is_in_zone == 0]
    if len(out_zone) > 0:
        chase_rate = (pd.to_numeric(out_zone['IsSwing'], errors='coerce').mean() * 100)
    else:
        chase_rate = 0
    
    # Average location
    avg_loc_height = pd.to_numeric(group_df['PlateLocHeight'], errors='coerce').mean()
    avg_loc_side = pd.to_numeric(group_df['PlateLocSide'], errors='coerce').mean()
    
    return {
        'Pitches': n_pitches,
        'Miss%': round(miss_rate, 1),
        'Whiff%': round(whiff_rate, 1),
        'Swing%': round(swing_rate, 1),
        'Chase%': round(chase_rate, 1),
        'Zone%': round(zone_rate, 1),
        'AvgLocHeight': round(avg_loc_height, 2) if not pd.isna(avg_loc_height) else None,
        'AvgLocSide': round(avg_loc_side, 2) if not pd.isna(avg_loc_side) else None,
    }


def generate_lookup_table(pitches_df, pitch_type, handedness, min_pitches=10):
    """
    Generate a complete lookup table for a pitch type and handedness.
    
    Uses CORE DIMENSIONS ONLY: Velo, IVB, HB (most important for outcomes).
    VAA, HAA, Extension can be added later as filters/adjustments.
    
    Args:
        pitches_df: Full DataFrame with all pitches
        pitch_type: Specific pitch type
        handedness: 'R' or 'L'
        min_pitches: Minimum pitches in bin to include
    
    Returns:
        DataFrame: Lookup table with bins and outcomes
    """
    # Bin the data
    binned_df = bin_pitch_data(pitches_df, pitch_type, handedness)
    
    if binned_df.empty:
        return pd.DataFrame()
    
    print(f"    Filtered to {len(binned_df)} pitches for {pitch_type} ({handedness})")
    
    # Group by CORE dimensions only (Velo + Movement)
    grouped = binned_df.groupby(
        ['VeloBin', 'IVB_Bin', 'HB_Bin'],
        observed=True,  # Only include observed combinations
        dropna=False  # Include NA bins
    )
    
    print(f"    Created {len(grouped)} unique bin combinations (3D: Velo+IVB+HB)")
    
    # Calculate outcomes for each group
    results = []
    bins_below_min = 0
    for bins, group in grouped:
        if len(group) >= min_pitches:
            metrics = calculate_outcome_metrics(group)
            
            # Add bin information
            result = {
                'VeloBin': str(bins[0]),
                'IVB_Bin': str(bins[1]),
                'HB_Bin': str(bins[2]),
                # Also calculate average VAA, HAA, Extension for this bin
                'AvgVAA': round(pd.to_numeric(group['VertApprAngle'], errors='coerce').mean(), 2),
                'AvgHAA': round(pd.to_numeric(group['HorzApprAngle'], errors='coerce').mean(), 2),
                'AvgExt': round(pd.to_numeric(group['Extension'], errors='coerce').mean(), 2),
            }
            result.update(metrics)
            results.append(result)
        else:
            bins_below_min += 1
    
    print(f"    {bins_below_min} bins had < {min_pitches} pitches (excluded)")
    print(f"    {len(results)} bins with >= {min_pitches} pitches (included)")
    
    return pd.DataFrame(results)


def generate_all_lookup_tables(pitches_csv_path, output_dir, min_pitches=10):
    """
    Generate lookup tables for all pitch types and handedness combinations.
    
    Args:
        pitches_csv_path: Path to pitches.csv
        output_dir: Directory to save lookup tables
        min_pitches: Minimum pitches per bin
    
    Returns:
        dict: Summary of generated tables
    """
    # Load data
    pitches = pd.read_csv(pitches_csv_path)
    
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    # Get unique pitch types (filter out undefined/empty)
    pitch_types = pitches['TaggedPitchType'].dropna().unique()
    pitch_types = [pt for pt in pitch_types if pt not in ['', 'Undefined', 'Other']]
    
    handedness_values = ['Right', 'Left']
    
    summary = []
    
    print(f"Found pitch types: {', '.join(pitch_types)}")
    print(f"Total pitches in dataset: {len(pitches)}")
    print()
    
    for pitch_type in pitch_types:
        if pd.isna(pitch_type) or pitch_type == '':
            continue
            
        for hand in handedness_values:
            print(f"Processing: {pitch_type} ({hand})...")
            
            # Generate lookup table
            lookup_table = generate_lookup_table(
                pitches, pitch_type, hand, min_pitches
            )
            
            print(f"  -> Generated {len(lookup_table)} bins")
            
            if not lookup_table.empty:
                # Save to CSV
                hand_code = 'RHP' if hand == 'Right' else 'LHP'
                filename = f"{pitch_type}_{hand_code}_outcomes.csv"
                filepath = output_path / filename
                
                lookup_table.to_csv(filepath, index=False)
                
                summary.append({
                    'PitchType': pitch_type,
                    'Hand': hand_code,
                    'Bins': len(lookup_table),
                    'TotalPitches': lookup_table['Pitches'].sum(),
                    'AvgMiss%': round(lookup_table['Miss%'].mean(), 1),
                    'File': filename
                })
                
                print(f"✓ Generated: {filename} ({len(lookup_table)} bins, {lookup_table['Pitches'].sum()} pitches)")
    
    # Save summary
    summary_df = pd.DataFrame(summary)
    summary_df.to_csv(output_path / '_summary.csv', index=False)
    
    return summary_df


def lookup_predicted_outcomes(lookup_table, velo, ivb, hb, vaa=None, haa=None, ext=None):
    """
    Look up predicted outcomes for given pitch characteristics.
    
    Matches on CORE dimensions (Velo, IVB, HB). VAA, HAA, Ext are optional for display.
    
    Args:
        lookup_table: DataFrame with lookup data
        velo, ivb, hb: Core pitch characteristics (required)
        vaa, haa, ext: Optional characteristics (for display only)
    
    Returns:
        dict: Predicted outcomes with confidence info
    """
    if lookup_table.empty:
        return None
    
    # Convert characteristics to bins (find which bin they fall into)
    velo_bin = find_bin(velo, lookup_table['VeloBin'].unique())
    ivb_bin = find_bin(ivb, lookup_table['IVB_Bin'].unique())
    hb_bin = find_bin(hb, lookup_table['HB_Bin'].unique())
    
    # Look up exact match on core dimensions
    matches = lookup_table[
        (lookup_table['VeloBin'] == velo_bin) &
        (lookup_table['IVB_Bin'] == ivb_bin) &
        (lookup_table['HB_Bin'] == hb_bin)
    ]
    
    if not matches.empty:
        row = matches.iloc[0]
        return {
            'Miss%': row['Miss%'],
            'Whiff%': row['Whiff%'],
            'Swing%': row['Swing%'],
            'Chase%': row['Chase%'],
            'Zone%': row['Zone%'],
            'Pitches': row['Pitches'],
            'AvgVAA': row['AvgVAA'],
            'AvgHAA': row['AvgHAA'],
            'AvgExt': row['AvgExt'],
            'Confidence': get_confidence_level(row['Pitches']),
            'MatchType': 'Exact'
        }
    
    # If no exact match, try relaxing constraints (nearest neighbor)
    return find_nearest_neighbor(lookup_table, velo, ivb, hb)


def find_bin(value, bin_strings):
    """
    Find which bin a value falls into from a list of bin strings.
    
    Args:
        value: Numeric value
        bin_strings: List of bin strings like '[89.0, 90.0)'
    
    Returns:
        str: Matching bin string or None
    """
    for bin_str in bin_strings:
        try:
            # Parse bin string like '[89.0, 90.0)'
            bin_str_clean = bin_str.strip('[]()').replace(' ', '')
            parts = bin_str_clean.split(',')
            if len(parts) == 2:
                lower = float(parts[0])
                upper = float(parts[1])
                
                # Check if value is in range (left-closed)
                if lower <= value < upper:
                    return bin_str
        except (ValueError, AttributeError):
            continue
    
    return None


def find_nearest_neighbor(lookup_table, velo, ivb, hb):
    """
    Find nearest neighbor in lookup table when exact match doesn't exist.
    
    Uses weighted distance across core dimensions (Velo, IVB, HB).
    
    Args:
        lookup_table: DataFrame with lookup data
        velo, ivb, hb: Target characteristics
    
    Returns:
        dict: Predicted outcomes from nearest neighbor with confidence note
    """
    # Extract midpoints from bin strings for distance calculation
    def bin_midpoint(bin_str):
        try:
            bin_str_clean = bin_str.strip('[]()').replace(' ', '')
            parts = bin_str_clean.split(',')
            if len(parts) == 2:
                return (float(parts[0]) + float(parts[1])) / 2
        except:
            pass
        return np.nan
    
    lookup_table = lookup_table.copy()
    lookup_table['Velo_mid'] = lookup_table['VeloBin'].apply(bin_midpoint)
    lookup_table['IVB_mid'] = lookup_table['IVB_Bin'].apply(bin_midpoint)
    lookup_table['HB_mid'] = lookup_table['HB_Bin'].apply(bin_midpoint)
    
    # Calculate weighted distance (prioritize velo, then movement)
    lookup_table['Distance'] = (
        ((lookup_table['Velo_mid'] - velo) ** 2) * 2.0 +  # Velo weight: 2x
        ((lookup_table['IVB_mid'] - ivb) ** 2) * 1.5 +     # IVB weight: 1.5x
        ((lookup_table['HB_mid'] - hb) ** 2) * 1.5         # HB weight: 1.5x
    ) ** 0.5
    
    # Find closest
    closest = lookup_table.nsmallest(1, 'Distance').iloc[0]
    
    return {
        'Miss%': closest['Miss%'],
        'Whiff%': closest['Whiff%'],
        'Swing%': closest['Swing%'],
        'Chase%': closest['Chase%'],
        'Zone%': closest['Zone%'],
        'Pitches': closest['Pitches'],
        'AvgVAA': closest['AvgVAA'],
        'AvgHAA': closest['AvgHAA'],
        'AvgExt': closest['AvgExt'],
        'Confidence': get_confidence_level(closest['Pitches'], nearest_neighbor=True),
        'MatchType': 'Nearest Neighbor',
        'Distance': round(closest['Distance'], 2)
    }


def get_confidence_level(n_pitches, nearest_neighbor=False):
    """
    Convert sample size to confidence level.
    
    Args:
        n_pitches: Number of pitches in bin
        nearest_neighbor: If True, reduce confidence by one level
    
    Returns:
        str: Confidence description with stars
    """
    if n_pitches >= 50:
        level = "★★★★★ Excellent"
    elif n_pitches >= 30:
        level = "★★★★☆ Good"
    elif n_pitches >= 20:
        level = "★★★☆☆ Fair"
    elif n_pitches >= 10:
        level = "★★☆☆☆ Limited"
    else:
        level = "★☆☆☆☆ Very Limited"
    
    if nearest_neighbor:
        # Reduce confidence when using nearest neighbor
        if "Excellent" in level:
            return "★★★★☆ Good (nearby match)"
        elif "Good" in level:
            return "★★★☆☆ Fair (nearby match)"
        elif "Fair" in level:
            return "★★☆☆☆ Limited (nearby match)"
        else:
            return "★☆☆☆☆ Very Limited (nearby match)"
    
    return level


if __name__ == "__main__":
    # Generate lookup tables
    print("Generating pitch outcome lookup tables...")
    print("=" * 60)
    
    summary = generate_all_lookup_tables(
        pitches_csv_path="C:/SmithMachine/out/pitches.csv",
        output_dir="C:/SmithMachine/lookup_tables",
        min_pitches=10
    )
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(summary.to_string(index=False))
    print(f"\nTotal tables generated: {len(summary)}")
    print(f"Total bins across all tables: {summary['Bins'].sum()}")
    print(f"Total pitches analyzed: {summary['TotalPitches'].sum()}")
