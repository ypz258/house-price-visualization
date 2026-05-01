"""
Houses API Router for Beijing Housing Price Analysis System.

This module provides REST API endpoints for querying housing data.
"""

from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Query

from services.data_service import get_houses, load_csv, preprocess_data
import pandas as pd
import numpy as np

# Create router with prefix
router = APIRouter(prefix="/api/houses", tags=["houses"])


@router.get("")
async def list_houses(
    region: Optional[str] = Query(None, description="Filter by district"),
    min_price: Optional[int] = Query(None, description="Minimum price in 万元", ge=0),
    max_price: Optional[int] = Query(None, description="Maximum price in 万元", ge=0),
    min_size: Optional[int] = Query(None, description="Minimum area in 平方米", ge=0),
    max_size: Optional[int] = Query(None, description="Maximum area in 平方米", ge=0),
    page: int = Query(1, description="Page number", ge=1),
    page_size: int = Query(20, description="Items per page", ge=1, le=100)
) -> Dict[str, Any]:
    """
    Get paginated list of houses with optional filters.
    """
    try:
        # Validate price range
        if min_price is not None and max_price is not None and min_price > max_price:
            raise HTTPException(
                status_code=400,
                detail="min_price cannot be greater than max_price"
            )

        # Validate size range
        if min_size is not None and max_size is not None and min_size > max_size:
            raise HTTPException(
                status_code=400,
                detail="min_size cannot be greater than max_size"
            )

        # Build filters dictionary
        filters = {}
        if region:
            filters['region'] = region
        if min_price is not None:
            filters['min_price'] = min_price
        if max_price is not None:
            filters['max_price'] = max_price
        if min_size is not None:
            filters['min_size'] = min_size
        if max_size is not None:
            filters['max_size'] = max_size

        # Get paginated data
        result = get_houses(
            page=page,
            page_size=page_size,
            filters=filters if filters else None
        )

        # Transform data to match frontend expected format
        transformed_data = []
        for item in result['data']:
            transformed_data.append({
                'description': item.get('description', ''),
                'region': item.get('region', ''),
                'total_price': item.get('total_price', 0),
                'unit_price': item.get('unit_price', 0),
                'area': item.get('area', 0),
                'layout': item.get('layout', ''),
                'floor_count': item.get('floor_count', 0),
                'renovation': item.get('renovation', ''),
                'direction': item.get('direction', ''),
                'room_num': item.get('room_num', 0),
                'hall_num': item.get('hall_num', 0),
                'build_year': item.get('build_year', 0),
            })

        # Calculate statistics
        df_raw = load_csv()
        df = preprocess_data(df_raw)

        # Return in frontend expected format
        return {
            "code": 200,
            "message": "success",
            "data": {
                "list": transformed_data,
                "total": result['total'],
                "stats": {
                    "total": len(df),
                    "avgPrice": round(df['total_price'].mean(), 1) if len(df) > 0 else 0,
                    "avgArea": round(df['area'].mean(), 1) if len(df) > 0 else 0
                }
            }
        }

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/regions")
async def get_regions() -> Dict[str, Any]:
    """
    Get list of unique regions for dropdown options.
    """
    try:
        # Load and preprocess data
        df_raw = load_csv()
        df = preprocess_data(df_raw)

        # Get unique regions and sort them
        regions = sorted(df['region'].dropna().unique().tolist())

        return {
            "code": 200,
            "message": "success",
            "data": regions
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load regions: {str(e)}"
        )
