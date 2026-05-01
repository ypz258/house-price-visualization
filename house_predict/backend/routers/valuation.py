"""
房产估值分析 API Router

提供价格合理性评估、特征重要性分析、批量偏差分析等功能。
将系统定位从"查价工具"升级为"智能估值引擎"。
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query
from services.model_service import (
    predict_price,
    load_model,
    get_available_regions,
    get_available_renovations,
)
from services.data_service import load_csv, preprocess_data
import numpy as np
import pandas as pd

router = APIRouter(prefix="/api/valuation", tags=["valuation"])


# ─────────────────────────────────────────
# 1. 单房源估值评估（对比预测价 vs 实际价）
# ─────────────────────────────────────────
class ValuationRequest:
    """估值请求 - 通过房源原始特征进行估值评估"""
    pass


@router.get("/single")
async def valuation_single(
    region: str = Query(..., description="地区"),
    area: float = Query(..., gt=0, description="面积(平方米)"),
    floor_count: int = Query(..., gt=0, description="总楼层"),
    room_num: int = Query(..., gt=0, description="室数"),
    renovation: str = Query(..., description="装修情况"),
    actual_price: float = Query(..., gt=0, description="实际挂牌价(万元)"),
) -> Dict[str, Any]:
    """
    单房源估值评估：对比模型预测价与实际挂牌价，判断高估/低估/合理。
    """
    try:
        predicted = predict_price(region, area, floor_count, room_num, renovation)
        deviation = (actual_price - predicted) / predicted
        deviation_pct = round(deviation * 100, 2)

        if deviation > 0.15:
            judgment = "高估"
            suggestion = "该房源挂牌价显著高于模型估值，建议谨慎购买，可尝试议价"
            level = "danger"
        elif deviation < -0.15:
            judgment = "低估"
            suggestion = "该房源挂牌价低于模型估值，可能存在性价比优势，值得关注"
            level = "success"
        else:
            judgment = "合理"
            suggestion = "该房源挂牌价处于合理区间，与市场均价基本一致"
            level = "warning"

        return {
            "code": 200,
            "data": {
                "actual_price": actual_price,
                "predicted_price": round(predicted, 2),
                "deviation_pct": deviation_pct,
                "judgment": judgment,
                "level": level,
                "suggestion": suggestion,
                "price_diff": round(actual_price - predicted, 2),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────
# 2. 批量偏差分析（全数据集）
# ─────────────────────────────────────────
@router.get("/batch")
async def valuation_batch(
    region: Optional[str] = Query(None, description="按地区筛选"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("deviation", description="排序字段: deviation/actual_price/predicted_price"),
    order: str = Query("desc", description="排序方向: asc/desc"),
) -> Dict[str, Any]:
    """
    批量估值偏差分析：对所有房源进行预测 vs 实际对比，标记高估/低估。
    """
    try:
        model, encoder, feature_columns = load_model()
        df_raw = load_csv()
        df = preprocess_data(df_raw)

        if region:
            df = df[df["region"] == region]

        feature_df = df[["region", "area", "floor_count", "room_num", "renovation"]].copy()
        feature_df = feature_df.dropna()

        numeric_features = feature_df[["area", "floor_count", "room_num"]].values
        categorical_df = feature_df[["region", "renovation"]]
        encoded_features = encoder.transform(categorical_df)
        X = np.hstack([numeric_features, encoded_features])

        predicted_prices = model.predict(X)

        result_df = df.loc[feature_df.index].copy()
        result_df["predicted_price"] = np.round(predicted_prices, 2)
        result_df["deviation"] = np.round(
            (result_df["total_price"] - result_df["predicted_price"])
            / result_df["predicted_price"]
            * 100,
            2,
        )
        result_df["judgment"] = result_df["deviation"].apply(
            lambda x: "高估" if x > 15 else ("低估" if x < -15 else "合理")
        )

        sort_col = sort_by if sort_by in result_df.columns else "deviation"
        ascending = order == "asc"
        result_df = result_df.sort_values(sort_col, ascending=ascending)

        total = len(result_df)
        start = (page - 1) * page_size
        page_df = result_df.iloc[start : start + page_size]

        stats = {
            "total": total,
            "overpriced": int((result_df["deviation"] > 15).sum()),
            "underpriced": int((result_df["deviation"] < -15).sum()),
            "reasonable": int(((result_df["deviation"] >= -15) & (result_df["deviation"] <= 15)).sum()),
            "avg_deviation": round(float(result_df["deviation"].mean()), 2),
            "median_deviation": round(float(result_df["deviation"].median()), 2),
        }

        columns = [
            "description", "region", "layout", "area", "renovation",
            "floor_count", "total_price", "predicted_price", "deviation", "judgment",
        ]
        available_cols = [c for c in columns if c in page_df.columns]
        data = page_df[available_cols].fillna("").to_dict("records")

        return {
            "code": 200,
            "data": {
                "stats": stats,
                "total": total,
                "page": page,
                "page_size": page_size,
                "records": data,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────
# 3. 特征重要性分析
# ─────────────────────────────────────────
@router.get("/feature-importance")
async def feature_importance() -> Dict[str, Any]:
    """
    获取决策树模型的特征重要性排名，量化每个因素对房价的贡献度。
    """
    try:
        model, encoder, feature_columns = load_model()
        importances = model.feature_importances_

        feature_importance_list = []
        for name, importance in zip(feature_columns, importances):
            feature_importance_list.append(
                {"feature": name, "importance": round(float(importance), 6)}
            )

        feature_importance_list.sort(key=lambda x: x["importance"], reverse=True)

        # 分组汇总
        group_stats = {}
        for item in feature_importance_list:
            name = item["feature"]
            if name.startswith("region_"):
                group = "地区(region)"
            elif name.startswith("renovation_"):
                group = "装修情况(renovation)"
            elif name == "area":
                group = "面积(area)"
            elif name == "floor_count":
                group = "楼层(floor_count)"
            elif name == "room_num":
                group = "户型(room_num)"
            else:
                group = name
            group_stats[group] = group_stats.get(group, 0) + item["importance"]

        group_list = [
            {"feature_group": k, "total_importance": round(v, 6)}
            for k, v in sorted(group_stats.items(), key=lambda x: x[1], reverse=True)
        ]

        return {
            "code": 200,
            "data": {
                "top_features": feature_importance_list[:15],
                "group_importance": group_list,
                "all_features": feature_importance_list,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────
# 4. What-if 分析（调整特征看价格变化）
# ─────────────────────────────────────────
@router.get("/whatif")
async def whatif_analysis(
    region: str = Query(..., description="地区"),
    renovation: str = Query(..., description="装修情况"),
    room_num: int = Query(2, gt=0, description="室数"),
) -> Dict[str, Any]:
    """
    What-if 分析：固定地区和装修，展示面积/楼层变化对价格的影响矩阵。
    """
    try:
        area_range = list(range(30, 301, 30))
        floor_range = [6, 12, 18, 24, 33]

        matrix = []
        for floor in floor_range:
            row = []
            for area in area_range:
                price = predict_price(region, area, floor, room_num, renovation)
                row.append(round(price, 1))
            matrix.append(row)

        return {
            "code": 200,
            "data": {
                "region": region,
                "renovation": renovation,
                "room_num": room_num,
                "area_labels": [f"{a}m2" for a in area_range],
                "floor_labels": [f"{f}层" for f in floor_range],
                "price_matrix": matrix,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────
# 5. 偏差分布统计（按地区/装修等分组）
# ─────────────────────────────────────────
@router.get("/deviation-stats")
async def deviation_stats(
    group_by: str = Query("region", description="分组字段: region/renovation/room_num"),
) -> Dict[str, Any]:
    """
    按指定维度分组统计偏差分布。
    """
    try:
        model, encoder, feature_columns = load_model()
        df_raw = load_csv()
        df = preprocess_data(df_raw)

        feature_df = df[["region", "area", "floor_count", "room_num", "renovation"]].copy()
        feature_df = feature_df.dropna()

        numeric_features = feature_df[["area", "floor_count", "room_num"]].values
        categorical_df = feature_df[["region", "renovation"]]
        encoded_features = encoder.transform(categorical_df)
        X = np.hstack([numeric_features, encoded_features])

        df.loc[feature_df.index, "predicted_price"] = np.round(model.predict(X), 2)
        df.loc[feature_df.index, "deviation"] = np.round(
            (df.loc[feature_df.index, "total_price"] - df.loc[feature_df.index, "predicted_price"])
            / df.loc[feature_df.index, "predicted_price"]
            * 100,
            2,
        )

        valid = df.loc[feature_df.index].dropna(subset=["deviation"])

        if group_by not in valid.columns:
            group_by = "region"

        grouped = valid.groupby(group_by)["deviation"].agg(["mean", "median", "std", "count"]).reset_index()
        grouped.columns = ["group", "avg_deviation", "median_deviation", "std_deviation", "count"]
        grouped["avg_deviation"] = grouped["avg_deviation"].round(2)
        grouped["median_deviation"] = grouped["median_deviation"].round(2)
        grouped["std_deviation"] = grouped["std_deviation"].round(2)
        grouped = grouped.sort_values("avg_deviation", ascending=False)

        return {
            "code": 200,
            "data": {
                "group_by": group_by,
                "groups": grouped.to_dict("records"),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
