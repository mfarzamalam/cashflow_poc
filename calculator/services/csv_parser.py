"""
CSV Parser Service

Parses and validates input CSV files containing employee data.
"""

import pandas as pd
from datetime import datetime
from typing import Tuple, List


REQUIRED_COLUMNS = ['emp_id', 'emp_name', 'date_birth', 'date_joining', 'salary']


class CSVValidationError(Exception):
    """Raised when CSV validation fails."""
    pass


def parse_input_csv(file_path: str) -> Tuple[pd.DataFrame, List[str]]:
    """
    Parse and validate input CSV file.

    Expected columns: emp_id, emp_name, date_birth, date_joining, salary

    Args:
        file_path: Path to the CSV file

    Returns:
        Tuple of (validated DataFrame, list of warnings)

    Raises:
        CSVValidationError: If required columns are missing or data is invalid
    """
    warnings = []

    # Read CSV file
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        raise CSVValidationError(f"Failed to read CSV file: {str(e)}")

    # Check for required columns
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        raise CSVValidationError(
            f"Missing required columns: {', '.join(missing_columns)}"
        )

    # Validate and convert data types
    df = _validate_and_convert_types(df, warnings)

    # Check for empty dataframe
    if df.empty:
        raise CSVValidationError("CSV file contains no data rows")

    return df, warnings


def _validate_and_convert_types(df: pd.DataFrame, warnings: List[str]) -> pd.DataFrame:
    """Validate and convert column data types."""

    # Validate emp_id (should be unique integers or strings)
    if df['emp_id'].duplicated().any():
        duplicates = df[df['emp_id'].duplicated()]['emp_id'].tolist()
        raise CSVValidationError(f"Duplicate emp_id values found: {duplicates}")

    # Convert date columns
    for date_col in ['date_birth', 'date_joining']:
        df[date_col] = _parse_date_column(df[date_col], date_col, warnings)

    # Validate salary (should be positive numbers)
    try:
        df['salary'] = pd.to_numeric(df['salary'], errors='coerce')
    except Exception:
        raise CSVValidationError("Invalid salary values - must be numeric")

    if df['salary'].isna().any():
        raise CSVValidationError("Some salary values are not valid numbers")

    if (df['salary'] <= 0).any():
        warnings.append("Some salary values are zero or negative")

    # Validate emp_name (should not be empty)
    if df['emp_name'].isna().any() or (df['emp_name'] == '').any():
        warnings.append("Some employee names are empty")

    return df


def _parse_date_column(series: pd.Series, column_name: str, warnings: List[str]) -> pd.Series:
    """
    Parse date column handling various formats including Excel serial dates.
    """
    result = []

    for idx, value in series.items():
        parsed_date = _parse_single_date(value, idx, column_name, warnings)
        result.append(parsed_date)

    return pd.Series(result, index=series.index)


def _parse_single_date(value, row_idx: int, column_name: str, warnings: List[str]):
    """Parse a single date value."""
    from datetime import date, timedelta

    if pd.isna(value):
        raise CSVValidationError(
            f"Missing {column_name} value at row {row_idx + 1}"
        )

    # Handle Excel serial date numbers
    if isinstance(value, (int, float)):
        try:
            # Excel serial date: days since 1899-12-30
            excel_epoch = date(1899, 12, 30)
            return excel_epoch + timedelta(days=int(value))
        except Exception:
            raise CSVValidationError(
                f"Invalid Excel date number in {column_name} at row {row_idx + 1}: {value}"
            )

    # Handle string dates
    if isinstance(value, str):
        # Try various date formats
        date_formats = [
            '%Y-%m-%d',      # 2024-01-15
            '%d-%m-%Y',      # 15-01-2024
            '%m/%d/%Y',      # 01/15/2024
            '%d/%m/%Y',      # 15/01/2024
            '%Y/%m/%d',      # 2024/01/15
        ]

        for fmt in date_formats:
            try:
                return datetime.strptime(value, fmt).date()
            except ValueError:
                continue

        raise CSVValidationError(
            f"Unable to parse date in {column_name} at row {row_idx + 1}: {value}"
        )

    # Handle datetime objects
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    raise CSVValidationError(
        f"Unexpected date type in {column_name} at row {row_idx + 1}: {type(value)}"
    )
