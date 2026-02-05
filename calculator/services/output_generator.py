"""
Output Generator Service

Generates output CSV files from calculation results.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Tuple


def generate_output_csv(results_df: pd.DataFrame, output_dir: Path) -> Tuple[str, Path]:
    """
    Generate output CSV file with calculation results.

    Args:
        results_df: DataFrame with calculation results
        output_dir: Directory to save the output file

    Returns:
        Tuple of (filename, full_path)
    """
    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'output_{timestamp}.csv'
    output_path = output_dir / filename

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Define column order for output
    columns = [
        'emp_id',
        'emp_name',
        'current_age',
        'year',
        'age',
        'future_salary',
        'px',
        'qx',
        'expected_death_outflow'
    ]

    # Ensure all columns exist
    for col in columns:
        if col not in results_df.columns:
            results_df[col] = None

    # Write CSV with proper formatting
    results_df[columns].to_csv(
        output_path,
        index=False,
        float_format='%.6f'  # 6 decimal places for probabilities
    )

    return filename, output_path


def generate_summary_csv(summary_df: pd.DataFrame, output_dir: Path) -> Tuple[str, Path]:
    """
    Generate summary CSV file with per-employee totals.

    Args:
        summary_df: DataFrame with summary data
        output_dir: Directory to save the output file

    Returns:
        Tuple of (filename, full_path)
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'summary_{timestamp}.csv'
    output_path = output_dir / filename

    output_dir.mkdir(parents=True, exist_ok=True)

    columns = [
        'emp_id',
        'emp_name',
        'current_age',
        'years_to_retirement',
        'total_expected_outflow'
    ]

    for col in columns:
        if col not in summary_df.columns:
            summary_df[col] = None

    summary_df[columns].to_csv(output_path, index=False)

    return filename, output_path
