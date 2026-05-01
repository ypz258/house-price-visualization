# Beijing Housing Price Analysis System

A full-stack web application for analyzing and predicting Beijing housing prices using machine learning.

## Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework for building APIs
- **Python 3.10+** - Programming language
- **Pandas** - Data manipulation and analysis
- **Scikit-learn** - Machine learning library
- **Joblib** - Model serialization

### Frontend
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Next-generation frontend tooling
- **Element Plus** - Vue 3 UI component library
- **ECharts** - Powerful charting library
- **Axios** - HTTP client

## Project Structure

```
E:\房价爬虫预测\
├── backend/
│   ├── main.py              # FastAPI application entry point
│   ├── requirements.txt     # Python dependencies
│   ├── .env.example         # Environment configuration template
│   ├── train_model.py       # Model training script
│   ├── models/              # Saved ML models
│   │   ├── decision_tree.pkl
│   │   ├── encoder.pkl
│   │   └── feature_columns.pkl
│   ├── routers/             # API route handlers
│   │   ├── houses.py        # House data endpoints
│   │   ├── predict.py       # Prediction endpoints
│   │   ├── charts.py        # Chart data endpoints
│   │   └── stats.py         # Statistics endpoints
│   ├── services/            # Business logic
│   │   ├── data_service.py  # Data loading and processing
│   │   └── model_service.py # ML model operations
│   └── tests/               # Unit tests
├── frontend/
│   ├── src/
│   │   ├── main.js          # Application entry
│   │   ├── App.vue          # Root component
│   │   ├── api/             # API client
│   │   ├── router/          # Vue Router config
│   │   ├── components/      # Reusable components
│   │   └── views/           # Page components
│   │       ├── Overview.vue # Dashboard overview
│   │       ├── Charts.vue   # Data visualization
│   │       ├── Stats.vue    # Statistical analysis
│   │       └── Predict.vue  # Price prediction
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── 链家网.csv               # Housing dataset
├── start.bat               # Windows startup script
└── README.md
```

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- npm or yarn

### Run with start.bat (Windows)

Simply double-click `start.bat` or run:
```bash
.\start.bat
```

This will:
1. Install backend dependencies
2. Start the backend server on port 8000
3. Install frontend dependencies
4. Start the frontend dev server on port 3000

### Manual Start

#### Backend
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

#### Train Model (First Time)
```bash
cd backend
python train_model.py
```

## API Endpoints

### Root
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API info and status |
| GET | `/health` | Health check |

### Houses (`/api/houses`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/houses` | List houses with pagination and filters |
| GET | `/api/houses/regions` | Get unique region list |

**Query Parameters for `/api/houses`:**
- `region` - Filter by district
- `min_price` - Minimum price (万元)
- `max_price` - Maximum price (万元)
- `min_size` - Minimum area (平方米)
- `max_size` - Maximum area (平方米)
- `page` - Page number (default: 1)
- `page_size` - Items per page (default: 20, max: 100)

### Prediction (`/api/predict`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/predict` | Predict house price |
| GET | `/api/predict/options` | Get available regions and renovations |

**Request Body for POST `/api/predict`:**
```json
{
  "region": "朝阳",
  "size": 80.5,
  "floor": 12,
  "room_num": 2,
  "renovation": "精装"
}
```

### Charts (`/api/charts`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/charts` | Get all chart configurations |

Returns chart data for:
- Region count distribution
- Region price comparison
- House area distribution
- Layout distribution

### Statistics (`/api/stats`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stats` | Get all statistics |
| GET | `/api/stats?type=price_dist` | Price distribution |
| GET | `/api/stats?type=region_rank` | Region ranking by price |
| GET | `/api/stats?type=size_price` | Size vs price correlation |
| GET | `/api/stats?type=year_trend` | Price trend by build year |

## API Documentation

Once the backend is running, access the interactive API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Features

1. **Data Overview** - View and filter housing listings with pagination
2. **Data Visualization** - Interactive charts showing price distributions, regional comparisons
3. **Statistical Analysis** - Detailed statistics on price trends and correlations
4. **Price Prediction** - ML-powered price prediction based on house features

## Development

### Backend Configuration
Copy `.env.example` to `.env` and modify:
```bash
cd backend
cp .env.example .env
```

### Running Tests
```bash
cd backend
pytest
```

### Building Frontend for Production
```bash
cd frontend
npm run build
```

## License

MIT License
