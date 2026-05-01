"""
Stats API Router for Beijing Housing Price Analysis System.

This module provides REST API endpoints for statistical analysis data.
"""

import pandas as pd
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query

from services.data_service import get_processed_data

# Create router with prefix
router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("")
async def get_stats(
    type: Optional[str] = Query(None, description="Type of statistics: price_dist, region_rank, size_price, year_trend")
) -> Dict[str, Any]:
    """
    Get statistical data for analysis.

    Args:
        type: Type of statistics to return:
            - price_dist: Price distribution histogram
            - region_rank: Regions ranked by average price
            - size_price: Size vs price scatter/bubble data
            - year_trend: Average price by year built

    Returns:
        Dictionary containing statistical data based on type
    """
    try:
        # Load preprocessed data (cached)
        df = get_processed_data()

        if type == "price_dist":
            data = _get_price_distribution(df)
        elif type == "region_rank":
            data = _get_region_rank(df)
        elif type == "size_price":
            data = _get_size_price(df)
        elif type == "year_trend":
            data = _get_year_trend(df)
        elif type is None:
            # Return all statistics if no type specified
            data = {
                "price_dist": _get_price_distribution(df),
                "region_rank": _get_region_rank(df),
                "size_price": _get_size_price(df),
                "year_trend": _get_year_trend(df)
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid type: {type}. Must be one of: price_dist, region_rank, size_price, year_trend"
            )

        return {
            "code": 200,
            "message": "success",
            "data": data
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate statistics: {str(e)}"
        )


def _get_price_distribution(df) -> Dict[str, Any]:
    """Generate price distribution histogram data."""
    bins = [0, 200, 400, 600, 800, 1000, 1500, 2000, float('inf')]
    bin_labels = ['0-200万', '200-400万', '400-600万', '600-800万', '800-1000万', '1000-1500万', '1500-2000万', '2000万+']

    df['price_bin'] = pd.cut(
        df['total_price'],
        bins=bins,
        labels=bin_labels,
        right=False
    )
    price_counts = df['price_bin'].value_counts().sort_index()

    return {
        "type": "price_dist",
        "title": "房价分布统计",
        "bins": bin_labels,
        "counts": price_counts.values.tolist(),
        "total": int(len(df))
    }


def _get_region_rank(df) -> Dict[str, Any]:
    """Generate region ranking by average price."""
    region_stats = df.groupby('region').agg({
        'unit_price': 'mean',
        'total_price': 'mean',
        'area': 'mean',
        'region': 'count'
    }).rename(columns={'region': 'count'})

    region_stats['unit_price'] = region_stats['unit_price'].round(0).astype(int)
    region_stats['total_price'] = region_stats['total_price'].round(1)
    region_stats['area'] = region_stats['area'].round(0).astype(int)
    region_stats = region_stats.sort_values('unit_price', ascending=False)

    return {
        "type": "region_rank",
        "title": "各区房价排名",
        "regions": region_stats.index.tolist(),
        "unit_prices": region_stats['unit_price'].values.tolist(),
        "avg_total_prices": region_stats['total_price'].values.tolist(),
        "avg_areas": region_stats['area'].values.tolist(),
        "counts": region_stats['count'].values.tolist()
    }


def _get_size_price(df) -> Dict[str, Any]:
    """Generate size vs price scatter/bubble data."""
    sample_size = min(1000, len(df))
    df_sample = df.sample(n=sample_size, random_state=42)

    scatter_data = []
    for _, row in df_sample.iterrows():
        scatter_data.append({
            "area": int(row['area']),
            "total_price": int(row['total_price']),
            "unit_price": int(row['unit_price']),
            "region": row['region']
        })

    correlation = df['area'].corr(df['total_price'])

    return {
        "type": "size_price",
        "title": "面积与价格关系",
        "points": scatter_data,
        "correlation": round(correlation, 3),
        "sample_size": sample_size,
        "total_size": len(df)
    }


def _get_year_trend(df) -> Dict[str, Any]:
    """Generate average price by build year."""
    df_with_year = df[df['build_year'].notna()].copy()

    year_stats = df_with_year.groupby('build_year').agg({
        'unit_price': 'mean',
        'total_price': 'mean',
        'area': 'mean',
        'build_year': 'count'
    }).rename(columns={'build_year': 'count'})

    year_stats['unit_price'] = year_stats['unit_price'].round(0).astype(int)
    year_stats['total_price'] = year_stats['total_price'].round(1)
    year_stats['area'] = year_stats['area'].round(0).astype(int)
    year_stats = year_stats.sort_index()

    return {
        "type": "year_trend",
        "title": "建造年份房价趋势",
        "years": [int(y) for y in year_stats.index.tolist()],
        "unit_prices": year_stats['unit_price'].values.tolist(),
        "avg_total_prices": year_stats['total_price'].values.tolist(),
        "avg_areas": year_stats['area'].values.tolist(),
        "counts": year_stats['count'].values.tolist()
    }
