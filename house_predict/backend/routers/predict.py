"""
Prediction API Router for Beijing Housing Price Analysis System.

This module provides REST API endpoints for housing price predictions.
"""

from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field, validator
import database
from deps import get_current_user

from services.model_service import predict_price, get_available_regions, get_available_renovations

# Create router with prefix
router = APIRouter(prefix="/api/predict", tags=["predict"])


class PredictRequest(BaseModel):
    """Request model for price prediction."""
    region: str = Field(..., description="District name (e.g., 朝阳)")
    area: float = Field(..., gt=0, description="Area in square meters")
    floor_count: int = Field(..., gt=0, description="Floor count of the building")
    room_num: int = Field(..., gt=0, description="Number of rooms")
    renovation: str = Field(..., description="Renovation type (e.g., 精装)")

    @validator('region')
    def validate_region(cls, v):
        if not v or not v.strip():
            raise ValueError('Region cannot be empty')
        return v.strip()

    @validator('renovation')
    def validate_renovation(cls, v):
        if not v or not v.strip():
            raise ValueError('Renovation cannot be empty')
        return v.strip()


@router.post("")
async def predict_house_price(
    request: PredictRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """Predict housing price based on input features. Requires login."""
    try:
        predicted_price = predict_price(
            region=request.region,
            size=request.area,
            floor=request.floor_count,
            room_num=request.room_num,
            renovation=request.renovation
        )

        # Save prediction record
        conn = database.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO predictions (user_id, region, area, floor_count, room_num, renovation, predicted_price)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (current_user["id"], request.region, request.area, request.floor_count,
             request.room_num, request.renovation, predicted_price)
        )
        conn.commit()
        record_id = cursor.lastrowid
        conn.close()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "record_id": record_id,
                "predicted_price": round(predicted_price, 2),
                "unit": "万元",
                "input": {
                    "region": request.region,
                    "area": request.area,
                    "floor_count": request.floor_count,
                    "room_num": request.room_num,
                    "renovation": request.renovation
                }
            }
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=f"Model files not found: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@router.get("/options")
async def get_prediction_options() -> Dict[str, Any]:
    """
    Get available options for prediction form dropdowns.

    Returns:
        Dictionary containing:
            - regions: List of available district names
            - renovations: List of available renovation types
    """
    try:
        regions = get_available_regions()
        renovations = get_available_renovations()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "regions": regions,
                "renovations": renovations
            }
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load options: {str(e)}"
        )
