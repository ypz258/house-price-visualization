"""
Charts API Router for Beijing Housing Price Analysis System.

This module provides REST API endpoints for visualization chart data.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, List
from fastapi import APIRouter, HTTPException

from services.data_service import get_processed_data

# Create router with prefix
router = APIRouter(prefix="/api/charts", tags=["charts"])


@router.get("")
async def get_charts() -> Dict[str, Any]:
    """
    Get visualization data for frontend ECharts.

    Returns:
        Dictionary containing a list of chart configurations:
            - region_count: Bar chart of house counts by region
            - region_price: Bar chart of average unit prices by region
            - size_dist: Histogram of house area distribution
            - layout_count: Bar chart of layout distribution
    """
    try:
        # Load preprocessed data (cached)
        df = get_processed_data()

        charts = []

        # 1. Region Count Chart - 各区域房屋数量对比
        region_counts = df['region'].value_counts().sort_values(ascending=False)
        charts.append({
            "id": "region_count",
            "title": "各区域房屋数量对比",
            "type": "bar",
            "data": {
                "xAxis": region_counts.index.tolist(),
                "yAxis": region_counts.values.tolist(),
                "yAxisName": "房屋数量"
            }
        })

        # 2. Region Price Chart - 各区域房屋单价对比
        region_prices = df.groupby('region')['unit_price'].mean().sort_values(ascending=False)
        region_prices_rounded = region_prices.round(0).astype(int)
        charts.append({
            "id": "region_price",
            "title": "各区域房屋单价对比",
            "type": "bar",
            "data": {
                "xAxis": region_prices_rounded.index.tolist(),
                "yAxis": region_prices_rounded.values.tolist(),
                "yAxisName": "平均单价(元/平)",
                "rotate": 45
            }
        })

        # 3. Size Distribution Chart - 房屋面积分布
        bins = [0, 50, 100, 150, 200, 250, float('inf')]
        bin_labels = ['0-50', '50-100', '100-150', '150-200', '200-250', '250+']

        size_bins = pd.cut(df['area'], bins=bins, labels=bin_labels, right=False)
        size_counts = size_bins.value_counts().sort_index()

        charts.append({
            "id": "size_dist",
            "title": "房屋面积分布",
            "type": "bar",
            "data": {
                "xAxis": bin_labels,
                "yAxis": size_counts.values.tolist(),
                "yAxisName": "房屋数量"
            }
        })

        # 4. Layout Distribution Chart - 户型分布统计
        layout_counts = df['layout'].value_counts().head(10)
        charts.append({
            "id": "layout_count",
            "title": "户型分布统计 (Top 10)",
            "type": "horizontalBar",
            "data": {
                "yAxis": layout_counts.index.tolist(),
                "xAxis": layout_counts.values.tolist(),
                "xAxisName": "房屋数量"
            }
        })

        # 5. Renovation Pie - 装修类型占比
        reno_counts = df['renovation'].value_counts()
        charts.append({
            "id": "renovation_pie",
            "title": "装修类型占比",
            "type": "pie",
            "data": {
                "data": [{"name": k, "value": int(v)} for k, v in reno_counts.items()]
            }
        })

        # 6. Direction Radar - 朝向分布统计
        direction_map = {
            '南': 0, '北': 0, '东': 0, '西': 0,
            '东南': 0, '西南': 0, '东北': 0, '西北': 0
        }
        for d in df['direction'].dropna():
            for key in direction_map:
                if key in d:
                    direction_map[key] += 1
        max_val = max(direction_map.values()) if direction_map.values() else 1
        charts.append({
            "id": "direction_radar",
            "title": "朝向分布统计",
            "type": "radar",
            "data": {
                "indicators": [{"name": k, "max": max_val} for k in direction_map.keys()],
                "values": list(direction_map.values())
            }
        })

        # 7. Region Heatmap - 区域价格热力矩阵
        price_bins = [0, 200, 400, 600, 800, 1000, 1500, float('inf')]
        price_labels = ['0-200万', '200-400万', '400-600万', '600-800万', '800-1000万', '1000-1500万', '1500万+']
        top_regions = df['region'].value_counts().head(10).index.tolist()
        heat_data = []
        for i, region in enumerate(top_regions):
            region_df = df[df['region'] == region]
            binned = pd.cut(region_df['total_price'], bins=price_bins, labels=range(len(price_labels)), right=False)
            for j, count in binned.value_counts().sort_index().items():
                if count > 0:
                    heat_data.append([j, i, int(count)])
        charts.append({
            "id": "region_heatmap",
            "title": "区域价格热力矩阵",
            "type": "heatmap",
            "data": {
                "xAxis": price_labels,
                "yAxis": top_regions,
                "data": heat_data,
                "max": max(d[2] for d in heat_data) if heat_data else 100
            }
        })

        # 8. Price-Size Scatter with Regression - 面积-价格散点图(含回归线)
        sample_size = min(500, len(df))
        df_sample = df.sample(n=sample_size, random_state=42)
        scatter_points = [[int(row['area']), int(row['total_price'])] for _, row in df_sample.iterrows()]
        # Simple linear regression
        areas = df_sample['area'].values
        prices = df_sample['total_price'].values
        if len(areas) > 1:
            slope = np.cov(areas, prices)[0, 1] / np.var(areas)
            intercept = prices.mean() - slope * areas.mean()
            x_min, x_max = int(areas.min()), int(areas.max())
            regression = [[x_min, round(slope * x_min + intercept, 1)], [x_max, round(slope * x_max + intercept, 1)]]
        else:
            regression = []
        charts.append({
            "id": "price_size_scatter",
            "title": "面积-价格散点图(含回归线)",
            "type": "scatterWithLine",
            "data": {
                "scatter": scatter_points,
                "regression": regression,
                "xAxisName": "面积(平方米)",
                "yAxisName": "总价(万元)"
            }
        })

        # 9. Year Price Multi-Line - 建造年份价格趋势
        df_year = df[df['build_year'].notna()].copy()
        year_stats = df_year.groupby('build_year').agg(
            avg_unit_price=('unit_price', 'mean'),
            avg_total_price=('total_price', 'mean'),
            count=('unit_price', 'count')
        ).sort_index()
        year_stats = year_stats[year_stats['count'] >= 5]
        charts.append({
            "id": "year_price_line",
            "title": "建造年份价格趋势",
            "type": "multiLine",
            "data": {
                "xAxis": [str(int(y)) for y in year_stats.index.tolist()],
                "series": [
                    {"name": "平均单价(元/平)", "data": [int(v) for v in year_stats['avg_unit_price'].round(0).tolist()]},
                    {"name": "平均总价(万元)", "data": [round(v, 1) for v in year_stats['avg_total_price'].tolist()]}
                ]
            }
        })

        # 10. Region Boxplot - 各区域单价箱线图
        top8_regions = df['region'].value_counts().head(8).index.tolist()
        box_data = []
        outliers = []
        boxplot_regions = []
        for i, region in enumerate(top8_regions):
            prices_region = df[df['region'] == region]['unit_price'].sort_values()
            if len(prices_region) < 4:
                continue
            q1 = prices_region.quantile(0.25)
            q2 = prices_region.quantile(0.50)
            q3 = prices_region.quantile(0.75)
            iqr = q3 - q1
            whisker_low = max(prices_region.min(), q1 - 1.5 * iqr)
            whisker_high = min(prices_region.max(), q3 + 1.5 * iqr)
            box_data.append([int(whisker_low), int(q1), int(q2), int(q3), int(whisker_high)])
            boxplot_regions.append(region)
            for p in prices_region:
                if p < whisker_low or p > whisker_high:
                    outliers.append([len(box_data) - 1, int(p)])
        charts.append({
            "id": "region_boxplot",
            "title": "各区域单价箱线图",
            "type": "boxplot",
            "data": {
                "xAxis": boxplot_regions,
                "boxData": box_data,
                "outliers": outliers
            }
        })

        # 11. Region Treemap - 区域房源数量树图
        region_tree = df['region'].value_counts()
        charts.append({
            "id": "region_treemap",
            "title": "区域房源数量树图",
            "type": "treemap",
            "data": {
                "children": [{"name": k, "value": int(v)} for k, v in region_tree.items()]
            }
        })

        # 12. Price Funnel - 价格区间漏斗图
        funnel_bins = [0, 200, 400, 600, 800, 1000, 1500, 2000, float('inf')]
        funnel_labels = ['0-200万', '200-400万', '400-600万', '600-800万', '800-1000万', '1000-1500万', '1500-2000万', '2000万+']
        df_funnel = df.copy()
        df_funnel['price_bin'] = pd.cut(df_funnel['total_price'], bins=funnel_bins, labels=funnel_labels, right=False)
        funnel_counts = df_funnel['price_bin'].value_counts().reindex(funnel_labels).fillna(0).astype(int)
        charts.append({
            "id": "price_funnel",
            "title": "价格区间漏斗图",
            "type": "funnel",
            "data": {
                "data": [{"name": label, "value": int(count)} for label, count in zip(funnel_labels, funnel_counts)]
            }
        })

        # 13. Region Sunburst - 区域价格旭日图
        sunburst_data = []
        for region in top8_regions[:5]:
            region_df = df[df['region'] == region]
            binned = pd.cut(region_df['total_price'], bins=[0, 300, 600, 1000, float('inf')],
                            labels=['300万以内', '300-600万', '600-1000万', '1000万+'], right=False)
            children = [{"name": k, "value": int(v)} for k, v in binned.value_counts().items() if v > 0]
            sunburst_data.append({"name": region, "children": children})
        charts.append({
            "id": "region_sunburst",
            "title": "区域价格旭日图",
            "type": "sunburst",
            "data": {
                "data": sunburst_data
            }
        })

        # 14. Top Expensive Gauge - 最高单价仪表盘
        max_unit_price = int(df['unit_price'].max())
        gauge_max = (max_unit_price // 50000 + 1) * 50000
        charts.append({
            "id": "top_expensive_gauge",
            "title": "最高单价仪表盘",
            "type": "gauge",
            "data": {
                "value": max_unit_price,
                "name": "最高单价(元/平)",
                "max": gauge_max
            }
        })

        return {
            "code": 200,
            "message": "success",
            "data": charts
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate charts: {str(e)}"
        )
