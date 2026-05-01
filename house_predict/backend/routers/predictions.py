"""
Predictions API Router for Beijing Housing Price Analysis System.
Provides prediction record listing and deletion.
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException

from deps import get_current_user, require_admin
import database

router = APIRouter(prefix="/api/predictions", tags=["predictions"])


@router.get("")
async def get_my_predictions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """Get current user's prediction records with pagination."""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM predictions WHERE user_id = ?", (current_user["id"],))
    total = cursor.fetchone()[0]
    offset = (page - 1) * page_size
    cursor.execute(
        """SELECT id, region, area, floor_count, room_num, renovation, predicted_price, created_at
           FROM predictions WHERE user_id = ? ORDER BY created_at DESC LIMIT ? OFFSET ?""",
        (current_user["id"], page_size, offset)
    )
    records = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {
        "code": 200,
        "message": "success",
        "data": {"total": total, "page": page, "page_size": page_size, "data": records}
    }


@router.get("/all")
async def get_all_predictions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: Dict[str, Any] = Depends(require_admin)
) -> Dict[str, Any]:
    """Admin: get all prediction records with pagination."""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM predictions")
    total = cursor.fetchone()[0]
    offset = (page - 1) * page_size
    cursor.execute(
        """SELECT p.id, p.region, p.area, p.floor_count, p.room_num, p.renovation,
                  p.predicted_price, p.created_at, p.user_id, u.username
           FROM predictions p LEFT JOIN users u ON p.user_id = u.id
           ORDER BY p.created_at DESC LIMIT ? OFFSET ?""",
        (page_size, offset)
    )
    records = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {
        "code": 200,
        "message": "success",
        "data": {"total": total, "page": page, "page_size": page_size, "data": records}
    }


@router.delete("/{prediction_id}")
async def delete_prediction(
    prediction_id: int,
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """Delete a prediction record (user can only delete their own, admin can delete any)."""
    conn = database.get_connection()
    cursor = conn.cursor()
    if current_user["role"] == "admin":
        cursor.execute("DELETE FROM predictions WHERE id = ?", (prediction_id,))
    else:
        cursor.execute(
            "DELETE FROM predictions WHERE id = ? AND user_id = ?",
            (prediction_id, current_user["id"])
        )
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    if not deleted:
        raise HTTPException(status_code=404, detail="Prediction record not found")
    return {"code": 200, "message": "Prediction record deleted"}
