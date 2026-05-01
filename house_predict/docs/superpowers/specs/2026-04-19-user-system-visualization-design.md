# User System & Visualization Expansion Design

**Date**: 2026-04-19
**Status**: Approved
**Scope**: Add user authentication system and expand visualization chart types

## Overview

Add a complete user management system (registration, login, profile, admin) and expand the visualization page with 10 additional ECharts chart types to the existing Beijing Housing Price Analysis system.

## Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Database | SQLite | Lightweight, no extra install, Python built-in |
| Authentication | JWT Token | Fits SPA architecture, stateless |
| Admin creation | Init script | Default admin/admin123 on DB initialization |
| Prediction records | Auto-save | Every prediction automatically saved to DB |
| Chart organization | Expand existing Charts page | Keep all charts in one page |
| Architecture | Integrated (Approach A) | Add modules to existing FastAPI app |

## Database Schema

### users table

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user',  -- 'user' or 'admin'
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### predictions table

```sql
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    region TEXT NOT NULL,
    area REAL NOT NULL,
    floor_count INTEGER NOT NULL,
    room_num INTEGER NOT NULL,
    renovation TEXT NOT NULL,
    predicted_price REAL NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

## Backend Architecture

### New files

```
backend/
├── database.py              # SQLite connection, init, migration
├── deps.py                  # Dependency injection (get_current_user, require_admin)
├── services/
│   └── user_service.py      # User CRUD, password hashing, JWT generation
├── routers/
│   ├── auth.py              # POST /api/auth/register, POST /api/auth/login
│   ├── users.py             # User management endpoints
│   └── predictions.py       # Prediction record endpoints
```

### API Endpoints

#### Auth (`/api/auth`)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| POST | `/api/auth/register` | Register new user | Public |
| POST | `/api/auth/login` | Login, return JWT | Public |

#### Users (`/api/users`)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | `/api/users/me` | Get current user info | User |
| PUT | `/api/users/me` | Update username/password | User |
| GET | `/api/users` | List users (paginated) | Admin |
| PUT | `/api/users/{id}` | Update user info | Admin |
| DELETE | `/api/users/{id}` | Delete user | Admin |

#### Predictions (`/api/predictions`)

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | `/api/predictions` | Get current user's predictions (paginated) | User |
| GET | `/api/predictions/all` | Get all predictions (paginated) | Admin |
| DELETE | `/api/predictions/{id}` | Delete prediction record | User (own) |

#### Modified: Predict (`/api/predict`)

- Add JWT auth dependency (login required)
- Auto-save prediction to predictions table after successful prediction
- Return record id in response

### JWT Flow

```
Login -> validate password -> generate JWT (user_id, role, exp) -> return to frontend
Frontend stores in localStorage -> send via Authorization: Bearer <token>
Backend deps.py parses token -> injects current user info
```

### New Python Dependencies

```
python-jose[cryptography]>=3.3.0   # JWT encode/decode
passlib[bcrypt]>=1.7.4             # Password hashing
```

## Frontend Architecture

### New routes

| Path | Page | Auth |
|------|------|------|
| `/login` | Login page | Public |
| `/register` | Register page | Public |
| `/profile` | User profile (edit name/password + prediction history) | User |
| `/admin/users` | Admin - user management | Admin |
| `/admin/predictions` | Admin - prediction record management | Admin |

### New files

```
frontend/src/
├── views/
│   ├── Login.vue               # Login form
│   ├── Register.vue            # Registration form
│   ├── Profile.vue             # Personal center
│   └── admin/
│       ├── UserManage.vue      # User CRUD table
│       └── PredManage.vue      # Prediction records table
├── components/
│   └── AdminLayout.vue         # Admin layout (optional, may reuse App layout)
└── stores/
    └── user.js                 # User state (reactive store, no Pinia needed)
```

### App.vue modifications

- Add user info area to header (right side)
  - Logged in: show username + avatar dropdown menu (profile, logout)
  - Not logged in: show "Login" button
- Sidebar menu additions:
  - "Personal Center" menu item (visible when logged in)
  - "User Management" menu item (visible to admin only)
- Route guard in router/index.js:
  - `/login`, `/register`: redirect to home if already logged in
  - `/predict`: redirect to login if not authenticated
  - `/profile`: redirect to login if not authenticated
  - `/admin/*`: redirect to home if not admin

### API module modifications (`api/index.js`)

- Add JWT token to request interceptor (from localStorage)
- Add 401 response handling (redirect to login)
- New API functions: register, login, getUserInfo, updateProfile, getUsers, deleteUser, getPredictions, getAllPredictions, deletePrediction

## Visualization Expansion

### New chart types (10 additions)

All new charts served via existing `GET /api/charts` endpoint, rendered on existing Charts.vue page.

| ID | Title | ECharts Type | Data Source |
|----|-------|-------------|-------------|
| `renovation_pie` | 装修类型占比 | pie | Group by renovation, count |
| `direction_radar` | 朝向分布统计 | radar | Group by direction, count, radar indicators |
| `region_heatmap` | 区域价格热力矩阵 | heatmap | Region x price range, count as value |
| `price_size_scatter` | 面积-价格散点图(含回归线) | scatter + line | Sample points + linear regression |
| `year_price_line` | 建造年份价格趋势 | multiLine | Year x (unit_price, total_price, count) |
| `region_boxplot` | 各区域价格箱线图 | boxplot | Group by region, calculate quartiles |
| `region_treemap` | 区域房源数量树图 | treemap | Region house counts as tree |
| `price_funnel` | 价格区间漏斗图 | funnel | Price range bins as funnel stages |
| `region_sunburst` | 区域价格旭日图 | sunburst | Region + price range hierarchy |
| `top_expensive_gauge` | 最高单价仪表盘 | gauge | Max unit price as gauge value |

### Chart data format specifications

#### pie (renovation_pie)
Backend returns:
```json
{
  "type": "pie",
  "data": {
    "data": [{"name": "精装", "value": 5000}, {"name": "简装", "value": 3000}, {"name": "毛坯", "value": 1200}, {"name": "其他", "value": 800}]
  }
}
```
Frontend renders pie chart with renovation names as labels, counts as values.

#### radar (direction_radar)
Backend returns:
```json
{
  "type": "radar",
  "data": {
    "indicators": [{"name": "南", "max": 5000}, {"name": "北", "max": 5000}, ...],
    "values": [3200, 2800, ...]
  }
}
```
Frontend renders radar chart with direction names as indicator labels, house counts as values.

#### scatterWithLine (price_size_scatter)
Backend returns:
```json
{
  "type": "scatterWithLine",
  "data": {
    "scatter": [[85, 585], [120, 900], ...],
    "regression": [[30, 200], [300, 2500]]
  }
}
```
Frontend renders scatter series + a line series overlay (regression line). Two series in one chart.

#### boxplot (region_boxplot)
Backend returns:
```json
{
  "type": "boxplot",
  "data": {
    "xAxis": ["朝阳", "海淀", ...],
    "boxData": [[min, Q1, median, Q3, max], ...],
    "outliers": [[0, 5000], [1, 8000], ...]
  }
}
```
Frontend renders boxplot series + outlier scatter series.

#### heatmap (region_heatmap)
Backend returns:
```json
{
  "type": "heatmap",
  "data": {
    "xAxis": ["0-200万", "200-400万", ...],
    "yAxis": ["朝阳", "海淀", ...],
    "data": [[0, 0, 120], [0, 1, 85], ...],
    "max": 500
  }
}
```
Frontend renders heatmap with visualMap for color gradient.

#### treemap (region_treemap)
Backend returns:
```json
{
  "type": "treemap",
  "data": {
    "children": [{"name": "朝阳", "value": 3200}, {"name": "海淀", "value": 2800}, ...]
  }
}
```

#### funnel (price_funnel)
Backend returns:
```json
{
  "type": "funnel",
  "data": {
    "data": [{"name": "0-200万", "value": 3200}, {"name": "200-400万", "value": 2800}, ...]
  }
}
```

#### sunburst (region_sunburst)
Backend returns:
```json
{
  "type": "sunburst",
  "data": {
    "data": [
      {"name": "朝阳", "children": [{"name": "0-200万", "value": 500}, {"name": "200-400万", "value": 800}, ...]},
      ...
    ]
  }
}
```

#### gauge (top_expensive_gauge)
Backend returns:
```json
{
  "type": "gauge",
  "data": {
    "value": 185000,
    "name": "最高单价(元/平)",
    "max": 200000
  }
}
```

#### multiLine (year_price_line)
Backend returns:
```json
{
  "type": "multiLine",
  "data": {
    "xAxis": ["1980", "1985", "1990", ...],
    "series": [
      {"name": "平均单价", "data": [5000, 6000, 8000, ...]},
      {"name": "平均总价", "data": [50, 60, 80, ...]}
    ]
  }
}
```

### ChartPanel.vue modifications

Extend `chartOption` computed property to handle new types:
- `bar` - already supported
- `horizontalBar` - already supported
- `line` - already supported
- `scatter` - already supported
- `pie` - already supported (data format updated)
- `radar` - new: radar indicators + data
- `scatterWithLine` - new: scatter series + line series overlay for regression
- `heatmap` - new: x/y categories + visualMap
- `boxplot` - new: boxplot series + outlier scatter series
- `treemap` - new: tree-structured data
- `funnel` - new: name/value pairs
- `sunburst` - new: hierarchical data
- `gauge` - new: single value + range
- `multiLine` - new: multiple series on same chart

## Implementation Order

1. Backend database setup (database.py, init script with default admin)
2. Backend user service (password hashing, JWT)
3. Backend auth routes (register, login)
4. Backend dependency injection (get_current_user, require_admin)
5. Backend user management routes
6. Backend prediction routes + modify predict endpoint
7. Backend new chart data endpoints
8. Frontend user store + API functions
9. Frontend login/register pages
10. Frontend route guards + App.vue modifications
11. Frontend profile page
12. Frontend admin pages
13. Frontend ChartPanel.vue chart type expansion
14. Frontend Charts.vue integration
15. Testing & integration

## Configuration

### JWT Configuration

JWT settings managed via environment variables or `.env` file (with `.env.example` as template):

```
SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24
DATABASE_URL=sqlite:///./house_predict.db
```

- `SECRET_KEY`: Used to sign JWT tokens. Auto-generated on first run if not set (stored in database.py module variable for development convenience).
- `JWT_ALGORITHM`: Default HS256.
- `JWT_EXPIRE_HOURS`: Token expiration time, default 24 hours.
- `DATABASE_URL`: SQLite database file path, default `./house_predict.db`.

### database.py initialization

On startup, `database.py` checks if the DB file exists. If not:
1. Creates the SQLite file and runs `CREATE TABLE` statements.
2. Inserts default admin user: username=`admin`, password=`admin123` (bcrypt hashed).
3. Logs a warning to change the default admin password.

## Security Considerations

- Passwords hashed with bcrypt (never stored in plain text)
- JWT tokens expire after configurable time (default 24h)
- JWT secret key configurable via env var, auto-generated if not set
- Token stored in localStorage (acceptable for this project scope)
- Admin routes protected by role check middleware
- Users can only access/delete their own prediction records
- CORS configured for development (allow_origins=["*"])

## Backward Compatibility

### Predict endpoint migration

The existing `POST /api/predict` endpoint currently requires no authentication. Adding JWT auth is a **breaking change** for any unauthenticated callers. Migration strategy:

1. The predict endpoint will require JWT authentication.
2. All other existing endpoints (`GET /api/houses`, `GET /api/charts`, `GET /api/stats`) remain **public** (no auth required) — they only serve read-only CSV data.
3. Only `/api/predict`, `/api/predictions`, `/api/users`, `/api/auth` require authentication.
4. Frontend will handle the transition by checking auth state before allowing prediction access.

### Unchanged endpoints

These endpoints remain unchanged and public:
- `GET /api/houses` - House listing (public)
- `GET /api/houses/regions` - Region list (public)
- `GET /api/charts` - Chart data (public)
- `GET /api/stats` - Statistics (public)
- `GET /api/predict/options` - Prediction form options (public)
