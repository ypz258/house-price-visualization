# 北京链家房价分析与预测系统 - 实施计划

## 目标
构建一个 FastAPI + Vue.js 的前后端分离应用，实现数据可视化展示、房价预测和统计分析功能。

## 技术栈
- **后端**: FastAPI, Pandas, NumPy, scikit-learn. joblib
- **前端**: Vue 3. Vue Router. Element Plus. ECharts 5. axios
- **数据**: CSV 文件

---

## Phase 1: 后端基础架构

### Task 1.1: 创建后端项目结构
- [ ] 创建 `backend/` 目录结构
- [ ] 创建 `backend/requirements.txt`
- [ ] 创建 `backend/main.py` (FastAPI 入口)
- [ ] 创建 `backend/routers/__init__.py`
- [ ] 创建 `backend/services/__init__.py`
- [ ] 创建 `backend/models/` 目录

### Task 1.2: 实现数据服务层
- [ ] 创建 `backend/services/data_service.py`
- [ ] 实现 `load_csv()` 函数 - 加载链家网.csv
- [ ] 实现 `preprocess_data()` 函数 - 数据预处理
- [ ] 实现 `get_houses()` 函数 - 分页查询
- [ ] 编写单元测试验证数据加载

### Task 1.3: 实现房源数据 API
- [ ] 创建 `backend/routers/houses.py`
- [ ] 实现 `GET /api/houses` 接口
- [ ] 支持分页和筛选参数
- [ ] 编写接口测试

---

## Phase 2: 模型训练与预测服务

### Task 2.1: 训练并保存模型
- [ ] 创建 `train_model.py` 脚本
- [ ] 从原始 CSV 提取特征
- [ ] 训练决策树模型
- [ ] 保存 `decision_tree.pkl`. `encoder.pkl`. `feature_columns.pkl`
- [ ] 验证模型加载和预测功能

### Task 2.2: 实现预测服务
- [ ] 创建 `backend/services/model_service.py`
- [ ] 实现 `load_model()` 函数
- [ ] 实现 `predict_price()` 函数
- [ ] 处理特征编码对齐
- [ ] 编写单元测试

### Task 2.3: 实现预测 API
- [ ] 创建 `backend/routers/predict.py`
- [ ] 定义请求模型 `PredictRequest`
- [ ] 实现 `POST /api/predict` 接口
- [ ] 添加输入验证
- [ ] 编写接口测试

---

## Phase 3: 图表与统计 API

### Task 3.1: 实现可视化图表 API
- [ ] 创建 `backend/routers/charts.py`
- [ ] 实现 `GET /api/charts` 接口
- [ ] 生成区域数量对比图数据
- [ ] 生成区域单价对比图数据
- [ ] 生成面积分布图数据
- [ ] 生成户型统计图数据
- [ ] 编写接口测试

### Task 3.2: 实现统计分析 API
- [ ] 创建 `backend/routers/stats.py`
- [ ] 实现 `GET /api/stats?type=price_dist`
- [ ] 实现 `GET /api/stats?type=region_rank`
- [ ] 实现 `GET /api/stats?type=size_price`
- [ ] 实现 `GET /api/stats?type=year_trend`
- [ ] 编写接口测试

---

## Phase 4: 前端基础架构

### Task 4.1: 创建 Vue 项目
- [ ] 使用 `npm create vue@latest` 创建项目
- [ ] 安装依赖: element-plus. echarts. axios. vue-router
- [ ] 配置 vite.config.js (代理设置)
- [ ] 创建目录结构 (views/. components/. api/)

### Task 4.2: 配置路由和布局
- [ ] 配置 Vue Router 路由
- [ ] 创建 `App.vue` 主布局
- [ ] 创建顶部导航组件
- [ ] 创建侧边栏菜单
- [ ] 测试路由跳转

### Task 4.3: 封装 API 请求
- [ ] 创建 `src/api/index.js`
- [ ] 封装 axios 实例
- [ ] 实现 `getHouses()` API
- [ ] 实现 `getCharts()` API
- [ ] 实现 `predictPrice()` API
- [ ] 实现 `getStats()` API

---

## Phase 5: 前端页面实现

### Task 5.1: 数据概览页
- [ ] 创建 `src/views/Overview.vue`
- [ ] 展示数据总量统计卡片
- [ ] 展示字段说明表格
- [ ] 实现样本数据预览表格
- [ ] 测试页面功能

### Task 5.2: 可视化图表页
- [ ] 创建 `src/components/ChartPanel.vue` 通用组件
- [ ] 创建 `src/views/Charts.vue`
- [ ] 使用 ECharts 渲染柱状图
- [ ] 使用 ECharts 渲染直方图
- [ ] 使用 ECharts 渲染散点图
- [ ] 测试图表展示

### Task 5.3: 房价预测页
- [ ] 创建 `src/views/Predict.vue`
- [ ] 创建输入表单 (Element Plus Form)
- [ ] 实现地区下拉选择
- [ ] 实现装修情况下拉选择
- [ ] 实现数值输入框 (面积/楼层/户型)
- [ ] 实现预测结果展示
- [ ] 测试预测功能

### Task 5.4: 统计分析页
- [ ] 创建 `src/views/Stats.vue`
- [ ] 实现价格分布直方图
- [ ] 实现地区价格排行条形图
- [ ] 实现面积-价格气泡图
- [ ] 实现年均价趋势折线图
- [ ] 测试统计分析功能

---

## Phase 6: 集成测试与优化

### Task 6.1: 端到端测试
- [ ] 测试数据概览页面
- [ ] 测试可视化图表页面
- [ ] 测试房价预测功能
- [ ] 测试统计分析页面
- [ ] 测试分页和筛选功能

### Task 6.2: 优化与完善
- [ ] 添加加载状态
- [ ] 添加错误处理和提示
- [ ] 优化响应式布局
- [ ] 添加 CORS 配置
- [ ] 最终验收测试

---

## 文件清单

### 后端文件
```
backend/
├── main.py                 # FastAPI 入口
├── requirements.txt        # Python 依赖
├── routers/
│   ├── __init__.py
│   ├── houses.py          # 房源数据 API
│   ├── charts.py          # 可视化图表 API
│   ├── predict.py         # 房价预测 API
│   └── stats.py           # 统计数据 API
├── services/
│   ├── __init__.py
│   ├── data_service.py    # CSV 数据处理
│   └── model_service.py   # 模型预测服务
└── models/
    ├── decision_tree.pkl  # 决策树模型
    ├── encoder.pkl        # 独热编码器
    └── feature_columns.pkl # 特征列名
```

### 前端文件
```
frontend/
├── package.json
├── vite.config.js
├── src/
│   ├── main.js
│   ├── App.vue
│   ├── router/
│   │   └── index.js
│   ├── api/
│   │   └── index.js
│   ├── views/
│   │   ├── Overview.vue
│   │   ├── Charts.vue
│   │   ├── Predict.vue
│   │   └── Stats.vue
│   └── components/
│       └── ChartPanel.vue
```

---

## 执行顺序
1. Phase 1 → 后端基础
2. Phase 2 → 模型训练与预测
3. Phase 3 → 图表 API
4. Phase 4 → 前端基础
5. Phase 5 → 前端页面
6. Phase 6 → 集成测试

## 预估总任务数
- Phase 1: 3 tasks
- Phase 2: 3 tasks
- Phase 3: 2 tasks
- Phase 4: 3 tasks
- Phase 5: 4 tasks
- Phase 6: 2 tasks
- **总计: 17 tasks**
