# 北京链家房价分析与预测系统 - 设计文档

## 概述

基于现有的链家网北京二手房数据分析项目，构建一个 FastAPI + Vue.js 的前后端分离应用，提供数据可视化展示、房价预测和统计分析功能。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端框架 | Vue 3 + Vue Router |
| UI 组件库 | Element Plus |
| 图表库 | ECharts 5 |
| 后端框架 | FastAPI |
| 数据处理 | Pandas + NumPy |
| 机器学习 | scikit-learn (决策树) |
| 数据存储 | CSV 文件 |

## 项目结构

```
房价爬虫预测/
├── backend/                   # FastAPI 后端
│   ├── main.py               # 应用入口
│   ├── routers/
│   │   ├── houses.py         # 房源数据 API
│   │   ├── charts.py         # 可视化图表 API
│   │   ├── predict.py        # 房价预测 API
│   │   └── stats.py          # 统计数据 API
│   ├── services/
│   │   ├── data_service.py   # CSV 数据读取与处理
│   │   └── model_service.py  # 决策树模型加载与预测
│   ├── models/
│   │   ├── decision_tree.pkl # 训练好的决策树模型
│   │   ├── encoder.pkl       # 独热编码器（OneHotEncoder）
│   │   └── feature_columns.pkl # 特征列名列表（用于对齐）
│   └── requirements.txt
│
├── frontend/                  # Vue.js 前端
│   ├── src/
│   │   ├── views/
│   │   │   ├── Overview.vue    # 数据概览页
│   │   │   ├── Charts.vue      # 可视化图表页
│   │   │   ├── Predict.vue     # 房价预测页
│   │   │   └── Stats.vue       # 统计分析页
│   │   ├── components/
│   │   │   └── ChartPanel.vue  # 通用图表组件
│   │   ├── api/
│   │   │   └── index.js        # API 请求封装
│   │   └── App.vue
│   └── package.json
│
├── 链家网.csv                  # 原始数据文件
└── 数据分析可视化.ipynb        # 原始分析文件（保留）
```

## 数据预处理

### 原始 CSV 字段
| 原始字段 | 示例值 | 预处理方式 |
|----------|--------|------------|
| 地区 | 东城 | 直接使用（需编码） |
| 面积 | 85.5平米 | 提取数字 → 85 |
| 楼层 | 中楼层(共12层) | 提取数字 → 12 |
| 布局 | 2室1厅 | 提取室数 → 2 |
| 装修情况 | 精装 | 直接使用（需编码） |
| 朝向 | 南 北 | 去空格 → 南北 |
| 建造年份 | 2010年 | 提取数字 → 2010 |

### 预处理函数
```python
def preprocess_data(df):
    # 面积: "85.5平米" → 85
    df['size'] = df['面积'].str.replace('平米', '').astype(float).astype(int)

    # 楼层: "中楼层(共12层)" → 12
    df['floor'] = df['楼层'].str.extract(r'\d+').astype(int)

    # 户型: "2室1厅" → 2
    df['room_num'] = df['布局'].str.extract(r'^(\d+)').astype(int)

    # 朝向: "南 北" → "南北"
    df['direction'] = df['朝向'].str.replace(' ', '')

    # 建造年份: "2010年" → 2010
    df['year'] = df['建造年份'].str.replace('年', '')

    return df
```

## API 设计

### 房源数据接口

**GET /api/houses**
- 功能: 获取房源列表，支持条件筛选
- 请求参数:
  - `region`: 地区筛选（可选）
  - `min_price`: 最低价格（可选）
  - `max_price`: 最高价格（可选）
  - `min_size`: 最小面积（可选）
  - `max_size`: 最大面积（可选）
  - `page`: 页码（默认 1）
  - `page_size`: 每页数量（默认 20）
- 响应:
```json
{
  "total": 24984,
  "page": 1,
  "page_size": 20,
  "data": [
    {
      "description": "房源描述",
      "location": "位置",
      "region": "地区",
      "layout": "户型",
      "size": 85,
      "direction": "朝向",
      "renovation": "装修",
      "floor": "楼层",
      "year": "建造年份",
      "price": 500
    }
  ]
}
```

### 可视化图表接口

**GET /api/charts**
- 功能: 获取可视化图表数据
- 响应:
```json
{
  "charts": [
    {
      "id": "region_count",
      "title": "各区域房屋数量对比",
      "type": "bar",
      "data": {
        "xAxis": ["朝阳", "海淀", "丰台", "昌平", "通州", "大兴", "东城", "西城", "顺义", "房山", "石景山", "门头沟", "怀柔", "密云", "平谷", "延庆"],
        "series": [
          {
            "name": "房屋数量",
            "data": [4500, 3800, 3200, 2800, 2500, 2200, 1800, 1600, 1400, 1200, 1000, 800, 600, 400, 200, 100]
          }
        ]
      }
    },
    {
      "id": "region_price",
      "title": "各区域房屋单价对比",
      "type": "bar",
      "data": {
        "xAxis": ["西城", "东城", "海淀", "朝阳", "丰台", "石景山", "通州", "大兴", "昌平", "顺义", "门头沟", "房山", "怀柔", "密云", "平谷", "延庆"],
        "series": [
          {
            "name": "均价(万/平)",
            "data": [10.2, 9.8, 8.5, 7.2, 5.8, 5.2, 4.5, 4.2, 3.8, 3.5, 3.2, 2.8, 2.5, 2.2, 1.8, 1.5]
          }
        ]
      }
    },
    {
      "id": "size_dist",
      "title": "房屋面积分布",
      "type": "histogram",
      "data": {
        "bins": [0, 50, 100, 150, 200, 250, 300, 400, 500],
        "counts": [3200, 8500, 6800, 3500, 1800, 900, 400, 200]
      }
    },
    {
      "id": "size_price_scatter",
      "title": "面积与房价关系",
      "type": "scatter",
      "data": {
        "points": [
          {"x": 60, "y": 450},
          {"x": 85, "y": 620},
          {"x": 120, "y": 880}
        ]
      }
    },
    {
      "id": "layout_count",
      "title": "户型分布统计",
      "type": "bar",
      "data": {
        "xAxis": ["2室1厅", "3室1厅", "3室2厅", "1室1厅", "2室2厅", "4室2厅"],
        "series": [
          {
            "name": "数量",
            "data": [9401, 3853, 3418, 2706, 1507, 1449]
          }
        ]
      }
    },
    {
      "id": "renovation_price",
      "title": "装修情况与房价",
      "type": "boxplot",
      "data": {
        "categories": ["精装", "简装", "其他", "毛坯"],
        "boxes": [
          {"min": 100, "q1": 300, "median": 500, "q3": 800, "max": 2000},
          {"min": 80, "q1": 250, "median": 420, "q3": 700, "max": 1800},
          {"min": 50, "q1": 200, "median": 350, "q3": 600, "max": 1500},
          {"min": 30, "q1": 150, "median": 280, "q3": 500, "max": 1200}
        ]
      }
    }
  ]
}
```

### 房价预测接口

**POST /api/predict**
- 功能: 根据输入特征预测房价
- 请求体:
```json
{
  "region": "朝阳",
  "size": 80,
  "floor": 6,
  "room_num": 2,
  "renovation": "精装"
}
```
- 响应:
```json
{
  "predicted_price": 520.5,
  "unit": "万元"
}
```

### 统计数据接口

**GET /api/stats**
- 功能: 获取统计数据用于额外图表
- 请求参数:
  - `type`: 统计类型 (`price_dist` / `region_rank` / `size_price` / `year_trend`)
- 响应示例 (type=price_dist):
```json
{
  "type": "price_dist",
  "title": "房价分布直方图",
  "data": {
    "bins": [0, 200, 400, 600, 800, 1000, 1500, 2000],
    "counts": [1200, 3400, 5600, 2800, 1200, 800, 400]
  }
}
```
- 响应示例 (type=region_rank):
```json
{
  "type": "region_rank",
  "title": "各地区均价排行",
  "data": {
    "regions": ["西城", "东城", "海淀", "朝阳", "丰台", "石景山", "通州", "大兴"],
    "avg_prices": [10.2, 9.8, 8.5, 7.2, 5.8, 5.2, 4.5, 4.2]
  }
}
```
- 响应示例 (type=size_price):
```json
{
  "type": "size_price",
  "title": "面积-价格关系气泡图",
  "data": {
    "points": [
      {"size": 60, "price": 450, "count": 120},
      {"size": 85, "price": 620, "count": 85}
    ]
  }
}
```
- 响应示例 (type=year_trend):
```json
{
  "type": "year_trend",
  "title": "各年份段均价趋势",
  "data": {
    "years": ["1950-1960", "1960-1970", "1970-1980", "1980-1990", "1990-2000", "2000-2010", "2010-2020", "2020-2023"],
    "avg_prices": [3.2, 3.5, 4.2, 5.8, 6.5, 7.2, 8.5, 9.1]
  }
}
```

## 前端页面设计

### 页面布局

```
┌─────────────────────────────────────────────────────┐
│  Header: 北京链家房价分析系统                            │
├─────────────────────────────────────────────────────┤
│  [数据概览]  [可视化图表]  [房价预测]  [统计分析]          │
├─────────────────────────────────────────────────────┤
│                                                     │
│                   页面内容区域                         │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 页面功能

| 页面 | 路由 | 功能 |
|------|------|------|
| 数据概览 | /overview | 数据总量统计、字段说明、样本数据预览表格 |
| 可视化图表 | /charts | 展示原 notebook 的分析图表（区域对比、面积分布、户型统计等） |
| 房价预测 | /predict | 表单输入（地区/面积/楼层/户型/装修）+ 预测结果展示 |
| 统计分析 | /stats | 价格分布直方图、地区价格排行、面积-价格气泡图、年均价趋势 |

## 预测模型

### 输入特征
| 字段 | 类型 | 说明 |
|------|------|------|
| region | string | 地区（需编码） |
| size | int | 面积（平方米） |
| floor | int | 楼层 |
| room_num | int | 室数 |
| renovation | string | 装修情况（需编码） |

### 模型文件生成

需要在 notebook 中执行以下代码，保存模型、编码器和特征列名：

```python
import joblib
import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeRegressor
from sklearn.preprocessing import OneHotEncoder

# 1. 准备训练数据
df = pd.read_csv('链家网.csv', encoding='utf-8')
# ... 执行预处理 ...

# 2. 准备特征
feature_cols = ['region', 'size', 'floor', 'room_num', 'renovation']
X = df[feature_cols].copy()
y = df['price']

# 3. 独热编码
categorical_cols = ['region', 'renovation']
encoder = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
X_encoded = encoder.fit_transform(X[categorical_cols])
X_numeric = X[['size', 'floor', 'room_num']].values
X_final = np.hstack([X_numeric, X_encoded])

# 4. 保存特征列名（用于预测时对齐）
feature_columns = (
    ['size', 'floor', 'room_num'] +
    list(encoder.get_feature_names_out(categorical_cols))
)

# 5. 训练模型
model = DecisionTreeRegressor(max_depth=10, random_state=42)
model.fit(X_final, y)

# 6. 保存所有必需文件
joblib.dump(model, 'backend/models/decision_tree.pkl')
joblib.dump(encoder, 'backend/models/encoder.pkl')
joblib.dump(feature_columns, 'backend/models/feature_columns.pkl')

print(f"模型训练完成，R² 得分: {model.score(X_final, y):.4f}")
```

### 预测服务逻辑

```python
def predict_price(input_data, model, encoder, feature_columns):
    # 1. 数值特征
    numeric_features = np.array([[
        input_data.size,
        input_data.floor,
        input_data.room_num
    ]])

    # 2. 类别特征编码
    categorical_features = np.array([[
        input_data.region,
        input_data.renovation
    ]])
    encoded_features = encoder.transform(categorical_features)

    # 3. 合并特征
    X = np.hstack([numeric_features, encoded_features])

    # 4. 预测
    predicted_price = model.predict(X)[0]
    return round(predicted_price, 1)
```

## 部署说明

### 开发环境

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# 前端
cd frontend
npm install
npm run dev
```

### 生产部署

```bash
# 前端打包
cd frontend
npm run build

# 将 dist 目录复制到 backend/static
# 启动后端即可访问完整应用
uvicorn main:app --port 8000
```

## 依赖清单

### 后端 (requirements.txt)
```
fastapi
uvicorn
pandas
numpy
scikit-learn
joblib
python-multipart
```

### 前端 (package.json)
```
vue
vue-router
element-plus
echarts
axios
```

## 非功能性需求

- 响应时间: API 响应 < 500ms
- 数据加载: 支持分页，避免一次性加载全部数据
- 错误处理: 统一的错误响应格式
- CORS: 开发环境允许前端跨域访问

## 成功标准

1. 用户可以查看所有可视化图表
2. 用户可以通过输入房屋信息获得房价预测
3. 用户可以查看额外的统计分析图表
4. 应用可以正常运行且无明显 bug
