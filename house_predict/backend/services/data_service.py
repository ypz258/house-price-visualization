"""
Data Service Layer for Beijing Housing Price Analysis System.

This module provides functions to load, preprocess, and query housing data
from the Lianjia (链家网) CSV file.
"""

import os
import re
from functools import lru_cache
from typing import Optional, Dict, List, Any
from pathlib import Path

import pandas as pd
import numpy as np

# Configuration
CSV_FILE_NAME = "链家网.csv"

# Pre-compiled regex patterns for performance
PATTERN_AREA = re.compile(r'(\d+(?:\.\d+)?)\s*平米')
PATTERN_FLOOR = re.compile(r'共(\d+)层')
PATTERN_LAYOUT = re.compile(r'^(\d+)室(\d+)厅')
PATTERN_YEAR = re.compile(r'(\d+)年')
PATTERN_PRICE = re.compile(r'([\d,]+)\s*万')
PATTERN_UNIT_PRICE = re.compile(r'([\d,]+)')


def _get_project_root() -> Path:
    """Get project root directory, looking for parent directories."""
    current = Path(__file__).resolve()
    while current != current.parent:
        if (current.name == "链家网.csv") or (current / "链家网.csv").exists():
            return current
        if current.parent is None:
            break
        current = current.parent
    # Fallback to current directory's parent
    return Path(__file__).resolve().parent.parent.parent


def get_csv_path() -> str:
    """Get the path to the CSV file."""
    project_root = _get_project_root()
    csv_path = project_root / CSV_FILE_NAME
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    return str(csv_path)


@lru_cache(maxsize=1)
def load_csv() -> pd.DataFrame:
    """
    Load housing data from the CSV file.

    Returns:
        pd.DataFrame: Raw DataFrame containing housing data from 链家网.csv

    Raises:
        FileNotFoundError: If the CSV file doesn't exist
        pd.errors.EmptyDataError: If the CSV file is empty
    """
    try:
        csv_path = get_csv_path()
        df = pd.read_csv(csv_path, encoding='utf-8')
        if df.empty:
            raise pd.errors.EmptyDataError("CSV file is empty")
        return df
    except FileNotFoundError:
        raise
    except pd.errors.EmptyDataError:
        raise


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Transform raw CSV data into clean, structured format.

    Args:
        df: Raw DataFrame from load_csv()

    Returns:
        pd.DataFrame: Processed DataFrame with clean column names and converted values

    Transformations:
        - 面积: "85.5平米" → 85 (int, rounded)
        - 楼层: "中楼层(共12层)" → 12 (extract total floor count)
        - 布局: "2室1厅" → extract room_num (2) and hall_num (1)
        - 朝向: "南 北" → "南北" (remove spaces)
        - 建造年份: "2010年" → 2010 (remove "年")
        - 总计: " 585万" → 585 (int, remove spaces and "万")
        - 单价: "94,584元/平" → 94584 (int, remove commas and text)
    """
    df_processed = df.copy()

    # Process 面积 (Area): "85.5平米" → 85 (int, rounded)
    def extract_area(x):
        if pd.isna(x) or not isinstance(x, str):
            return None
        match = PATTERN_AREA.search(x)
        if match:
            return int(round(float(match.group(1))))
        return None

    df_processed['area'] = df_processed['面积'].apply(extract_area)

    # Process 楼层 (Floor): "中楼层(共12层)" → 12 (extract total floor count)
    def extract_floor(x):
        if pd.isna(x) or not isinstance(x, str):
            return None
        match = PATTERN_FLOOR.search(x)
        if match:
            return int(match.group(1))
        return None

    df_processed['floor_count'] = df_processed['楼层'].apply(extract_floor)

    # Process 布局 (Layout): "2室1厅" → extract room_num and2) and hall_num (1)
    def extract_layout(x):
        if pd.isna(x) or not isinstance(x, str):
            return None, None
        match = PATTERN_LAYOUT.search(x)
        if match:
            return int(match.group(1)), int(match.group(2))
        return None, None

    layout_result = df_processed['布局'].apply(extract_layout)
    df_processed['room_num'] = [r[0] if r else None for r in layout_result]
    df_processed['hall_num'] = [r[1] if r else None for r in layout_result]

    # Process 朝向 (Direction): "南 北" → "南北" (remove spaces)
    df_processed['direction'] = df_processed['朝向'].apply(
        lambda x: x.replace(' ', '') if isinstance(x, str) else x
    )

    # Process 建造年份 (Year): "2010年" → 2010 (remove "年")
    def extract_year(x):
        if pd.isna(x) or not isinstance(x, str):
            return None
        match = PATTERN_YEAR.search(x)
        if match:
            return int(match.group(1))
        # Handle special cases
        if '板楼' in x or '塔楼' in x or '板塔结合' in x:
            return 2006  # Default year
        return None

    df_processed['build_year'] = df_processed['建造年份'].apply(extract_year)

    # Process 总计 (Total Price): " 585万" → 585 (int, remove spaces and "万")
    def extract_total_price(x):
        if pd.isna(x) or not isinstance(x, str):
            return None
        match = PATTERN_PRICE.search(x)
        if match:
            return int(match.group(1).replace(',', ''))
        return None
    df_processed['total_price'] = df_processed['总计'].apply(extract_total_price)

    # Process 单价 (Unit Price): "94,584元/平" → 94584 (int, remove commas)
    def extract_unit_price(x):
        if pd.isna(x) or not isinstance(x, str):
            return None
        match = PATTERN_UNIT_PRICE.search(x)
        if match:
            return int(match.group(1).replace(',', '').replace('元/平', ''))
        return None
    df_processed['unit_price'] = df_processed['单价'].apply(extract_unit_price)

    # Clean up NaN values
    df_processed = df_processed.dropna(subset=['area', 'floor_count', 'room_num', 'total_price'])

    # Select and rename columns for output
    result_columns = {
        '房源描述': 'description',
        '位置': 'location',
        '地区': 'region',
        '布局': 'layout',
        'area': 'area',
        'direction': 'direction',
        '装修情况': 'renovation',
        'floor_count': 'floor_count',
        'build_year': 'build_year',
        '总楼层': 'total_floors',
        'total_price': 'total_price',
        'unit_price': 'unit_price',
        'room_num': 'room_num',
        'hall_num': 'hall_num'
    }

    # Keep only columns that exist
    available_columns = [col for col in result_columns.keys() if col in df_processed.columns]
    df_result = df_processed[available_columns].rename(columns=result_columns)

    return df_result


@lru_cache(maxsize=1)
def get_processed_data() -> pd.DataFrame:
    """
    Get cached preprocessed data.

    This is a convenience function that loads and preprocesses data once,
    caching the result for subsequent calls.

    Returns:
        pd.DataFrame: Processed DataFrame
    """
    df_raw = load_csv()
    return preprocess_data(df_raw)


def validate_pagination(page: int, page_size: int) -> None:
    """Validate pagination parameters."""
    if page < 1:
        raise ValueError(f"Page must be >= 1, got {page}")
    if page_size < 1 or page_size > 100:
        raise ValueError(f"Page size must be between 1 and 100, got {page_size}")


def get_houses(
    page: int = 1,
    page_size: int = 10,
    filters: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Get paginated housing data with optional filtering.

    Args:
        page: Page number (1-indexed)
        page_size: Number of records per page
        filters: Optional dictionary with filter criteria:
            - region: Filter by district (e.g., "朝阳", "东城")
            - min_price: Minimum total price (万元)
            - max_price: Maximum total price (万元)
            - min_size: Minimum area (平方米)
            - max_size: Maximum area (平方米)

    Returns:
        Dict containing:
            - total: Total number of matching records
            - page: Current page number
            - page_size: Number of records per page
            - data: List of house records for current page
    """
    # Validate pagination parameters
    validate_pagination(page, page_size)

    # Load and preprocess data (uses cached data)
    df_raw = load_csv()
    df = preprocess_data(df_raw)

    # Apply filters if provided
    if filters:
        if 'region' in filters and filters['region']:
            df = df[df['region'] == filters['region']]

        if 'min_price' in filters and filters['min_price'] is not None:
            df = df[df['total_price'] >= filters['min_price']]

        if 'max_price' in filters and filters['max_price'] is not None:
            df = df[df['total_price'] <= filters['max_price']]

        if 'min_size' in filters and filters['min_size'] is not None:
            df = df[df['area'] >= filters['min_size']]

        if 'max_size' in filters and filters['max_size'] is not None:
            df = df[df['area'] <= filters['max_size']]

    # Calculate total count
    total = len(df)

    # Calculate pagination
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size

    # Get paginated data
    df_page = df.iloc[start_idx:end_idx]

    # Convert to list of dictionaries
    data = df_page.to_dict('records')

    return {
        'total': total,
        'page': page,
        'page_size': page_size,
        'data': data
    }
