# User System & Visualization Expansion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add user authentication (register/login, admin, prediction history) and expand the visualization page with 10 new ECharts chart types.

**Architecture:** Integrated into existing FastAPI backend. SQLite for user data, JWT for auth. Frontend adds auth pages, route guards, and new chart types to existing ChartPanel component.

**Tech Stack:** FastAPI, SQLite, python-jose (JWT), passlib/bcrypt, Vue 3, Element Plus, ECharts, Axios

---

## File Structure

### Backend — New Files
| File | Responsibility |
|------|---------------|
| `backend/database.py` | SQLite connection, table creation, default admin seeding |
| `backend/deps.py` | FastAPI dependencies: `get_current_user`, `require_admin` |
| `backend/services/user_service.py` | User CRUD, password hash/verify, JWT create/verify |
| `backend/routers/auth.py` | `POST /api/auth/register`, `POST /api/auth/login` |
| `backend/routers/users.py` | User management endpoints (me, admin CRUD) |
| `backend/routers/predictions.py` | Prediction record list/delete endpoints |

### Backend — Modified Files
| File | Change |
|------|--------|
| `backend/requirements.txt` | Add python-jose, passlib |
| `backend/main.py` | Import new routers, call `init_db()` on startup |
| `backend/routers/predict.py` | Add JWT auth dependency, auto-save to predictions table |
| `backend/routers/charts.py` | Add 10 new chart data generators |
| `backend/.env.example` | Add JWT config variables |

### Frontend — New Files
| File | Responsibility |
|------|---------------|
| `frontend/src/stores/user.js` | Reactive user state (token, user info, login/logout) |
| `frontend/src/views/Login.vue` | Login form page |
| `frontend/src/views/Register.vue` | Registration form page |
| `frontend/src/views/Profile.vue` | Edit name/password + prediction history table |
| `frontend/src/views/admin/UserManage.vue` | Admin user CRUD table |
| `frontend/src/views/admin/PredManage.vue` | Admin prediction records table |

### Frontend — Modified Files
| File | Change |
|------|--------|
| `frontend/src/api/index.js` | Auth interceptor, 401 handler, new API functions |
| `frontend/src/router/index.js` | New routes, navigation guards |
| `frontend/src/App.vue` | Header user area, conditional sidebar menus |
| `frontend/src/components/ChartPanel.vue` | Add 9 new chart type renderers |
| `frontend/src/views/Charts.vue` | Fix data adapter to skip transformation for new chart types |

---

## Task 1: Backend Database Foundation

**Files:**
- Create: `backend/database.py`
- Modify: `backend/requirements.txt`
- Modify: `backend/.env.example`

- [ ] **Step 1: Add new dependencies to requirements.txt**

In `backend/requirements.txt`, append:

```
# Authentication
python-jose[cryptography]>=3.3.0,<4.0.0
passlib[bcrypt]>=1.7.4,<2.0.0
```

- [ ] **Step 2: Update .env.example**

In `backend/.env.example`, append:

```
# JWT Configuration
SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=24
DATABASE_PATH=./house_predict.db
```

- [ ] **Step 3: Create database.py**

Create `backend/database.py`:

```python
"""
Database module for Beijing Housing Price Analysis System.
Handles SQLite connection, table creation, and default data seeding.
"""

import os
import sqlite3
from pathlib import Path

DATABASE_PATH = os.environ.get("DATABASE_PATH", str(Path(__file__).parent / "house_predict.db"))


def get_connection():
    """Get a SQLite database connection with row factory."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Initialize database tables and seed default admin if needed."""
    conn = get_connection()
    cursor = conn.cursor()

    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create predictions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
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
        )
    """)

    conn.commit()

    # Seed default admin if no users exist
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        from services.user_service import hash_password
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            ("admin", hash_password("admin123"), "admin")
        )
        conn.commit()
        print("[DB] Default admin created: admin / admin123 — please change the password!")
    else:
        print("[DB] Database initialized.")

    conn.close()
```

- [ ] **Step 4: Install new dependencies**

Run: `cd E:/house_predict/backend && pip install python-jose[cryptography] passlib[bcrypt]`

- [ ] **Step 5: Verify database creation works**

> Note: `user_service.py` must be created first (Task 2) before `init_db()` can run, because `init_db()` imports `hash_password`. You can skip this verification step and test after Task 2.

- [ ] **Step 6: Add .db to .gitignore and commit**

Add `*.db` to `.gitignore` (create the file if it doesn't exist at project root). Then:

```bash
git add backend/database.py backend/requirements.txt backend/.env.example .gitignore
git commit -m "feat: add SQLite database module with users and predictions tables"
```

---

## Task 2: Backend User Service

**Files:**
- Create: `backend/services/user_service.py`

- [ ] **Step 1: Create user_service.py**

Create `backend/services/user_service.py`:

```python
"""
User Service for Beijing Housing Price Analysis System.
Handles password hashing, JWT token management, and user CRUD operations.
"""

import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

from passlib.context import CryptContext
from jose import JWTError, jwt

import database

# Configuration
SECRET_KEY = os.environ.get("SECRET_KEY", "house-predict-dev-secret-key-2026")
JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_HOURS = int(os.environ.get("JWT_EXPIRE_HOURS", "24"))

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a plain text password."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """Create a JWT access token with expiration."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRE_HOURS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and validate a JWT token. Returns payload or None."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        return None


def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """Get user by username."""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, password_hash, role, created_at FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Get user by ID."""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role, created_at FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def create_user(username: str, password: str, role: str = "user") -> Dict[str, Any]:
    """Create a new user. Returns user dict without password_hash."""
    conn = database.get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, hash_password(password), role)
        )
        conn.commit()
        user_id = cursor.lastrowid
        return {"id": user_id, "username": username, "role": role}
    except Exception as e:
        raise ValueError(f"Failed to create user: {str(e)}")
    finally:
        conn.close()


def update_user(user_id: int, username: Optional[str] = None, password: Optional[str] = None, role: Optional[str] = None) -> bool:
    """Update user fields. Returns True if updated."""
    conn = database.get_connection()
    cursor = conn.cursor()
    updates = []
    params = []
    if username is not None:
        updates.append("username = ?")
        params.append(username)
    if password is not None:
        updates.append("password_hash = ?")
        params.append(hash_password(password))
    if role is not None:
        updates.append("role = ?")
        params.append(role)
    if not updates:
        conn.close()
        return False
    params.append(user_id)
    try:
        cursor.execute(f"UPDATE users SET {', '.join(updates)} WHERE id = ?", params)
        conn.commit()
        return cursor.rowcount > 0
    except Exception:
        return False
    finally:
        conn.close()


def delete_user(user_id: int) -> bool:
    """Delete a user by ID. Returns True if deleted."""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def list_users(page: int = 1, page_size: int = 20) -> Dict[str, Any]:
    """List all users with pagination."""
    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM users")
    total = cursor.fetchone()[0]
    offset = (page - 1) * page_size
    cursor.execute(
        "SELECT id, username, role, created_at FROM users ORDER BY id LIMIT ? OFFSET ?",
        (page_size, offset)
    )
    users = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {"total": total, "page": page, "page_size": page_size, "data": users}
```

- [ ] **Step 2: Verify user service works**

Run: `cd E:/house_predict/backend && python -c "from services.user_service import verify_password, hash_password; h = hash_password('test'); print(verify_password('test', h))"`
Expected: `True`

- [ ] **Step 3: Commit**

```bash
git add backend/services/user_service.py
git commit -m "feat: add user service with password hashing, JWT, and CRUD"
```

---

## Task 3: Backend Dependency Injection

**Files:**
- Create: `backend/deps.py`

- [ ] **Step 1: Create deps.py**

Create `backend/deps.py`:

```python
"""
FastAPI dependency injection for authentication and authorization.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Any

from services.user_service import decode_access_token, get_user_by_id

security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict[str, Any]:
    """Extract and validate current user from JWT token."""
    token = credentials.credentials
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    user = get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    return user


async def require_admin(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require the current user to be an admin."""
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user
```

- [ ] **Step 2: Commit**

```bash
git add backend/deps.py
git commit -m "feat: add auth dependency injection (get_current_user, require_admin)"
```

---

## Task 4: Backend Auth Routes

**Files:**
- Create: `backend/routers/auth.py`

- [ ] **Step 1: Create auth.py router**

Create `backend/routers/auth.py`:

```python
"""
Auth API Router for Beijing Housing Price Analysis System.
Provides user registration and login endpoints.
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, validator
from typing import Dict, Any

from services.user_service import (
    create_user, get_user_by_username, verify_password, create_access_token
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(..., min_length=6, max_length=100, description="Password")

    @validator('username')
    def validate_username(cls, v):
        if not v.strip():
            raise ValueError('Username cannot be empty')
        return v.strip()


class LoginRequest(BaseModel):
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")


@router.post("/register")
async def register(request: RegisterRequest) -> Dict[str, Any]:
    """Register a new user account."""
    existing = get_user_by_username(request.username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    user = create_user(request.username, request.password)
    token = create_access_token({"user_id": user["id"], "role": user["role"]})
    return {
        "code": 200,
        "message": "Registration successful",
        "data": {
            "token": token,
            "user": user
        }
    }


@router.post("/login")
async def login(request: LoginRequest) -> Dict[str, Any]:
    """Login and receive a JWT token."""
    user = get_user_by_username(request.username)
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )
    token = create_access_token({"user_id": user["id"], "role": user["role"]})
    return {
        "code": 200,
        "message": "Login successful",
        "data": {
            "token": token,
            "user": {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"]
            }
        }
    }
```

- [ ] **Step 2: Commit**

```bash
git add backend/routers/auth.py
git commit -m "feat: add auth routes (register and login)"
```

---

## Task 5: Backend User Management Routes

**Files:**
- Create: `backend/routers/users.py`

- [ ] **Step 1: Create users.py router**

Create `backend/routers/users.py`:

```python
"""
Users API Router for Beijing Housing Price Analysis System.
Provides user profile and admin user management endpoints.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Depends, Query, status
from pydantic import BaseModel, Field, validator

from deps import get_current_user, require_admin
from services.user_service import (
    get_user_by_id, get_user_by_username, update_user, delete_user, list_users
)

router = APIRouter(prefix="/api/users", tags=["users"])


class UpdateProfileRequest(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    password: Optional[str] = Field(None, min_length=6, max_length=100)

    @validator('username')
    def validate_username(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Username cannot be empty')
        return v.strip() if v else v


class AdminUpdateUserRequest(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    password: Optional[str] = Field(None, min_length=6, max_length=100)
    role: Optional[str] = Field(None, pattern="^(user|admin)$")


@router.get("/me")
async def get_my_profile(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Get current user's profile."""
    return {
        "code": 200,
        "message": "success",
        "data": current_user
    }


@router.put("/me")
async def update_my_profile(
    request: UpdateProfileRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:
    """Update current user's profile (username and/or password)."""
    if request.username and request.username != current_user["username"]:
        existing = get_user_by_username(request.username)
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
    success = update_user(
        user_id=current_user["id"],
        username=request.username,
        password=request.password
    )
    if not success:
        raise HTTPException(status_code=400, detail="No changes provided")
    updated_user = get_user_by_id(current_user["id"])
    return {
        "code": 200,
        "message": "Profile updated",
        "data": updated_user
    }


@router.get("")
async def admin_list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _admin: Dict[str, Any] = Depends(require_admin)
) -> Dict[str, Any]:
    """Admin: list all users with pagination."""
    result = list_users(page=page, page_size=page_size)
    return {
        "code": 200,
        "message": "success",
        "data": result
    }


@router.put("/{user_id}")
async def admin_update_user(
    user_id: int,
    request: AdminUpdateUserRequest,
    _admin: Dict[str, Any] = Depends(require_admin)
) -> Dict[str, Any]:
    """Admin: update any user's info."""
    target = get_user_by_id(user_id)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    if request.username and request.username != target["username"]:
        existing = get_user_by_username(request.username)
        if existing:
            raise HTTPException(status_code=400, detail="Username already exists")
    update_user(user_id, username=request.username, password=request.password, role=request.role)
    return {
        "code": 200,
        "message": "User updated",
        "data": get_user_by_id(user_id)
    }


@router.delete("/{user_id}")
async def admin_delete_user(
    user_id: int,
    _admin: Dict[str, Any] = Depends(require_admin)
) -> Dict[str, Any]:
    """Admin: delete a user."""
    if not delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "code": 200,
        "message": "User deleted"
    }
```

- [ ] **Step 2: Commit**

```bash
git add backend/routers/users.py
git commit -m "feat: add user management routes (profile + admin CRUD)"
```

---

## Task 6: Backend Prediction Record Routes + Modify Predict Endpoint

**Files:**
- Create: `backend/routers/predictions.py`
- Modify: `backend/routers/predict.py`

- [ ] **Step 1: Create predictions.py router**

Create `backend/routers/predictions.py`:

```python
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
    """Delete a prediction record (user can only delete their own)."""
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
```

- [ ] **Step 2: Modify predict.py to add auth and auto-save**

In `backend/routers/predict.py`:
- Add `from deps import get_current_user` and `import database`
- Add `current_user: Dict = Depends(get_current_user)` parameter to `predict_house_price`
- After prediction, insert a record into the predictions table
- Add `record_id` to the response

Replace the `predict_house_price` function with:

```python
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
```

Also add the missing imports at the top of `predict.py`:
```python
from typing import Dict, Any
from fastapi import Depends
import database
from deps import get_current_user
```

- [ ] **Step 3: Commit**

```bash
git add backend/routers/predictions.py backend/routers/predict.py
git commit -m "feat: add prediction records and auth to predict endpoint"
```

---

## Task 7: Wire Up Backend — main.py

**Files:**
- Modify: `backend/main.py`

- [ ] **Step 1: Add new routers and DB init to main.py**

In `backend/main.py`, add imports for new routers and `init_db`:

After the existing router imports, add:
```python
from routers.auth import router as auth_router
from routers.users import router as users_router
from routers.predictions import router as predictions_router
from database import init_db
```

After existing `app.include_router` lines, add:
```python
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(predictions_router)
```

Add a startup event handler before the `@app.get("/")` route:
```python
@app.on_event("startup")
async def startup():
    init_db()
```

- [ ] **Step 2: Verify backend starts**

Run: `cd E:/house_predict/backend && python -c "from main import app; print('OK')"`
Expected: `OK`

- [ ] **Step 3: Commit**

```bash
git add backend/main.py
git commit -m "feat: wire up auth, users, predictions routers and DB init"
```

---

## Task 8: Backend Chart Data Expansion

**Files:**
- Modify: `backend/routers/charts.py`

- [ ] **Step 1: Add 10 new chart data generators to charts.py**

In `backend/routers/charts.py`, extend the `get_charts` endpoint by adding these chart generators after the existing 4 charts. Append each chart dict to the `charts` list.

```python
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
# Only include years with >= 5 records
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

# 10. Region Boxplot - 各区域价格箱线图
top8_regions = df['region'].value_counts().head(8).index.tolist()
box_data = []
outliers = []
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
    for p in prices_region:
        if p < whisker_low or p > whisker_high:
            outliers.append([i, int(p)])
charts.append({
    "id": "region_boxplot",
    "title": "各区域单价箱线图",
    "type": "boxplot",
    "data": {
        "xAxis": top8_regions[:len(box_data)],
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
df['price_bin'] = pd.cut(df['total_price'], bins=funnel_bins, labels=funnel_labels, right=False)
funnel_counts = df['price_bin'].value_counts().reindex(funnel_labels).fillna(0).astype(int)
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
```

Make sure `import numpy as np` is at the top of the file (it's needed for regression).

- [ ] **Step 2: Verify charts endpoint works**

Run: `cd E:/house_predict/backend && python -c "from routers.charts import router; print('Charts router loaded OK')"`
Expected: `Charts router loaded OK`

- [ ] **Step 3: Commit**

```bash
git add backend/routers/charts.py
git commit -m "feat: add 10 new visualization chart types (pie, radar, heatmap, scatter+regression, multiline, boxplot, treemap, funnel, sunburst, gauge)"
```

---

## Task 9: Frontend User Store and API Functions

**Files:**
- Create: `frontend/src/stores/user.js`
- Modify: `frontend/src/api/index.js`

- [ ] **Step 1: Create user store**

Create `frontend/src/stores/user.js`:

```javascript
import { reactive } from 'vue'

const TOKEN_KEY = 'house_predict_token'

export const userStore = reactive({
  token: localStorage.getItem(TOKEN_KEY) || '',
  user: null,

  get isLoggedIn() {
    return !!this.token
  },

  get isAdmin() {
    return this.user?.role === 'admin'
  },

  setUser(user) {
    this.user = user
  },

  setToken(token) {
    this.token = token
    localStorage.setItem(TOKEN_KEY, token)
  },

  logout() {
    this.token = ''
    this.user = null
    localStorage.removeItem(TOKEN_KEY)
  }
})
```

- [ ] **Step 2: Update api/index.js with auth interceptor and new functions**

Replace the entire content of `frontend/src/api/index.js` with:

```javascript
import axios from 'axios'
import { userStore } from '@/stores/user'
import router from '@/router'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Request interceptor - attach JWT token
api.interceptors.request.use(
  config => {
    if (userStore.token) {
      config.headers.Authorization = `Bearer ${userStore.token}`
    }
    return config
  },
  error => Promise.reject(error)
)

// Response interceptor - handle 401
api.interceptors.response.use(
  response => response.data,
  error => {
    if (error.response?.status === 401) {
      userStore.logout()
      router.push('/login')
    }
    return Promise.reject(error)
  }
)

// ==================== House APIs ====================
export function getHouses(params) {
  return api.get('/houses', { params })
}

export function getRegions() {
  return api.get('/houses/regions')
}

// ==================== Chart APIs ====================
export function getCharts() {
  return api.get('/charts')
}

export function getStats(type) {
  return api.get('/stats', { params: { type } })
}

// ==================== Auth APIs ====================
export function register(data) {
  return api.post('/auth/register', data)
}

export function login(data) {
  return api.post('/auth/login', data)
}

// ==================== User APIs ====================
export function getUserInfo() {
  return api.get('/users/me')
}

export function updateProfile(data) {
  return api.put('/users/me', data)
}

export function getUsers(params) {
  return api.get('/users', { params })
}

export function updateUser(id, data) {
  return api.put(`/users/${id}`, data)
}

export function deleteUser(id) {
  return api.delete(`/users/${id}`)
}

// ==================== Prediction APIs ====================
export function predictPrice(data) {
  return api.post('/predict', data)
}

export function getPredictOptions() {
  return api.get('/predict/options')
}

export function getMyPredictions(params) {
  return api.get('/predictions', { params })
}

export function getAllPredictions(params) {
  return api.get('/predictions/all', { params })
}

export function deletePrediction(id) {
  return api.delete(`/predictions/${id}`)
}

export default api
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/stores/user.js frontend/src/api/index.js
git commit -m "feat: add user store and auth-aware API module"
```

---

## Task 10: Frontend Login & Register Pages

**Files:**
- Create: `frontend/src/views/Login.vue`
- Create: `frontend/src/views/Register.vue`

- [ ] **Step 1: Create Login.vue**

Create `frontend/src/views/Login.vue`:

```vue
<template>
  <div class="login-page">
    <el-card class="login-card">
      <template #header>
        <div class="card-header">
          <span>用户登录</span>
        </div>
      </template>
      <el-form ref="formRef" :model="formData" :rules="rules" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="formData.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="formData.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleLogin" :loading="loading" style="width: 100%">
            登录
          </el-button>
        </el-form-item>
        <div class="link-row">
          还没有账号？<router-link to="/register">立即注册</router-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { login, getUserInfo } from '@/api'
import { userStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)

const formData = reactive({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  if (!formRef.value) return
  try { await formRef.value.validate() } catch { return }

  loading.value = true
  try {
    const res = await login({ username: formData.username, password: formData.password })
    if (res.code === 200 && res.data) {
      userStore.setToken(res.data.token)
      userStore.setUser(res.data.user)
      ElMessage.success('登录成功')
      router.push('/')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: calc(100vh - 60px);
}
.login-card {
  width: 420px;
}
.card-header {
  font-weight: 600;
  font-size: 18px;
  text-align: center;
}
.link-row {
  text-align: center;
  color: #909399;
  font-size: 14px;
}
</style>
```

- [ ] **Step 2: Create Register.vue**

Create `frontend/src/views/Register.vue`:

```vue
<template>
  <div class="register-page">
    <el-card class="register-card">
      <template #header>
        <div class="card-header">
          <span>用户注册</span>
        </div>
      </template>
      <el-form ref="formRef" :model="formData" :rules="rules" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="formData.username" placeholder="3-50个字符" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="formData.password" type="password" placeholder="至少6个字符" show-password />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input v-model="formData.confirmPassword" type="password" placeholder="再次输入密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleRegister" :loading="loading" style="width: 100%">
            注册
          </el-button>
        </el-form-item>
        <div class="link-row">
          已有账号？<router-link to="/login">立即登录</router-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { register } from '@/api'
import { userStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)

const formData = reactive({ username: '', password: '', confirmPassword: '' })

const validateConfirm = (rule, value, callback) => {
  if (value !== formData.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为3-50个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirm, trigger: 'blur' }
  ]
}

const handleRegister = async () => {
  if (!formRef.value) return
  try { await formRef.value.validate() } catch { return }

  loading.value = true
  try {
    const res = await register({ username: formData.username, password: formData.password })
    if (res.code === 200 && res.data) {
      userStore.setToken(res.data.token)
      userStore.setUser(res.data.user)
      ElMessage.success('注册成功')
      router.push('/')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '注册失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: calc(100vh - 60px);
}
.register-card {
  width: 420px;
}
.card-header {
  font-weight: 600;
  font-size: 18px;
  text-align: center;
}
.link-row {
  text-align: center;
  color: #909399;
  font-size: 14px;
}
</style>
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/views/Login.vue frontend/src/views/Register.vue
git commit -m "feat: add login and register pages"
```

---

## Task 11: Frontend Router Guards and App.vue Updates

**Files:**
- Modify: `frontend/src/router/index.js`
- Modify: `frontend/src/App.vue`

- [ ] **Step 1: Update router/index.js with new routes and guards**

Replace the entire content of `frontend/src/router/index.js` with:

```javascript
import { createRouter, createWebHistory } from 'vue-router'
import { userStore } from '@/stores/user'

const routes = [
  { path: '/', redirect: '/overview' },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '登录', guest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/Register.vue'),
    meta: { title: '注册', guest: true }
  },
  {
    path: '/overview',
    name: 'Overview',
    component: () => import('../views/Overview.vue'),
    meta: { title: '数据概览' }
  },
  {
    path: '/charts',
    name: 'Charts',
    component: () => import('../views/Charts.vue'),
    meta: { title: '可视化图表' }
  },
  {
    path: '/predict',
    name: 'Predict',
    component: () => import('../views/Predict.vue'),
    meta: { title: '房价预测', requiresAuth: true }
  },
  {
    path: '/stats',
    name: 'Stats',
    component: () => import('../views/Stats.vue'),
    meta: { title: '统计分析' }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
    path: '/admin/users',
    name: 'UserManage',
    component: () => import('../views/admin/UserManage.vue'),
    meta: { title: '用户管理', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/predictions',
    name: 'PredManage',
    component: () => import('../views/admin/PredManage.vue'),
    meta: { title: '预测记录管理', requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 北京链家房价分析系统` : '北京链家房价分析系统'

  // Guest pages (login/register): redirect to home if already logged in
  if (to.meta.guest && userStore.isLoggedIn) {
    return next('/')
  }

  // Auth required pages: redirect to login if not logged in
  if (to.meta.requiresAuth && !userStore.isLoggedIn) {
    return next('/login')
  }

  // Admin required pages: redirect to home if not admin
  if (to.meta.requiresAdmin && !userStore.isAdmin) {
    return next('/')
  }

  next()
})

export default router
```

- [ ] **Step 2: Update App.vue with user header and conditional menus**

Replace the entire content of `frontend/src/App.vue` with:

```vue
<template>
  <el-container class="app-container">
    <el-header class="app-header">
      <div class="header-content">
        <h1 class="title">北京链家房价分析系统</h1>
      </div>
      <div class="header-right">
        <template v-if="userStore.isLoggedIn">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-icon><User /></el-icon>
              {{ userStore.user?.username }}
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button type="primary" size="small" @click="$router.push('/login')">登录</el-button>
        </template>
      </div>
    </el-header>
    <el-container>
      <el-aside width="200px" class="app-aside">
        <el-menu :default-active="activeMenu" router class="side-menu">
          <el-menu-item index="/overview">
            <el-icon><DataAnalysis /></el-icon>
            <span>数据概览</span>
          </el-menu-item>
          <el-menu-item index="/charts">
            <el-icon><TrendCharts /></el-icon>
            <span>可视化图表</span>
          </el-menu-item>
          <el-menu-item index="/predict" v-if="userStore.isLoggedIn">
            <el-icon><MagicStick /></el-icon>
            <span>房价预测</span>
          </el-menu-item>
          <el-menu-item index="/stats">
            <el-icon><Histogram /></el-icon>
            <span>统计分析</span>
          </el-menu-item>
          <el-menu-item index="/profile" v-if="userStore.isLoggedIn">
            <el-icon><UserFilled /></el-icon>
            <span>个人中心</span>
          </el-menu-item>
          <el-menu-item index="/admin/users" v-if="userStore.isAdmin">
            <el-icon><Setting /></el-icon>
            <span>用户管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { userStore } from '@/stores/user'
import { getUserInfo } from '@/api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()

const activeMenu = computed(() => route.path)

const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  }
}

// Restore user info on page refresh
onMounted(async () => {
  if (userStore.token && !userStore.user) {
    try {
      const res = await getUserInfo()
      if (res.code === 200 && res.data) {
        userStore.setUser(res.data)
      }
    } catch {
      userStore.logout()
    }
  }
})
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body, #app { height: 100%; width: 100%; }

.app-container { height: 100%; width: 100%; }

.app-header {
  background: linear-gradient(135deg, #409eff 0%, #66b1ff 100%);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.header-content { display: flex; align-items: center; }
.title { color: white; font-size: 20px; font-weight: 600; letter-spacing: 2px; }

.header-right { display: flex; align-items: center; }
.user-info {
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
}

.app-aside { background-color: #fff; box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1); }
.side-menu { border-right: none; height: 100%; }
.side-menu .el-menu-item { height: 56px; line-height: 56px; }
.side-menu .el-menu-item.is-active { background-color: #ecf5ff; color: #409eff; }
.side-menu .el-menu-item:hover { background-color: #f5f7fa; }

.app-main { background-color: #f5f7fa; padding: 20px; min-height: calc(100vh - 60px); }
</style>
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/router/index.js frontend/src/App.vue
git commit -m "feat: add route guards, auth menus, and user header to App.vue"
```

---

## Task 12: Frontend Profile Page

**Files:**
- Create: `frontend/src/views/Profile.vue`

- [ ] **Step 1: Create Profile.vue**

Create `frontend/src/views/Profile.vue`:

```vue
<template>
  <div class="profile-page">
    <!-- Edit Profile Card -->
    <el-card class="profile-card">
      <template #header>
        <div class="card-header"><span>个人信息</span></div>
      </template>
      <el-form ref="profileFormRef" :model="profileForm" :rules="profileRules" label-width="100px" style="max-width: 500px;">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="profileForm.username" />
        </el-form-item>
        <el-form-item label="新密码" prop="password">
          <el-input v-model="profileForm.password" type="password" placeholder="不修改请留空" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleUpdateProfile" :loading="saving">保存修改</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- Prediction History Card -->
    <el-card class="history-card">
      <template #header>
        <div class="card-header">
          <span>预测记录</span>
          <el-button type="primary" size="small" @click="fetchPredictions" :loading="loadingPreds">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </template>
      <el-table :data="predictions" stripe v-loading="loadingPreds" style="width: 100%">
        <el-table-column prop="region" label="地区" width="80" />
        <el-table-column prop="area" label="面积(㎡)" width="90" />
        <el-table-column prop="floor_count" label="楼层" width="70" />
        <el-table-column prop="room_num" label="户型" width="70" />
        <el-table-column prop="renovation" label="装修" width="80" />
        <el-table-column prop="predicted_price" label="预测价格(万元)" width="130">
          <template #default="{ row }">
            <span style="color: #F56C6C; font-weight: bold;">{{ row.predicted_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="预测时间" width="170" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" link @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="predPage"
          v-model:page-size="predPageSize"
          :total="predTotal"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchPredictions"
          @current-change="fetchPredictions"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getUserInfo, updateProfile, getMyPredictions, deletePrediction } from '@/api'
import { userStore } from '@/stores/user'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'

const profileFormRef = ref(null)
const saving = ref(false)
const loadingPreds = ref(false)
const predictions = ref([])
const predPage = ref(1)
const predPageSize = ref(10)
const predTotal = ref(0)

const profileForm = reactive({
  username: userStore.user?.username || '',
  password: ''
})

const profileRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为3-50个字符', trigger: 'blur' }
  ]
}

const handleUpdateProfile = async () => {
  if (!profileFormRef.value) return
  try { await profileFormRef.value.validate() } catch { return }

  saving.value = true
  try {
    const data = { username: profileForm.username }
    if (profileForm.password) data.password = profileForm.password
    const res = await updateProfile(data)
    if (res.code === 200) {
      userStore.setUser(res.data)
      profileForm.password = ''
      ElMessage.success('信息已更新')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '更新失败')
  } finally {
    saving.value = false
  }
}

const fetchPredictions = async () => {
  loadingPreds.value = true
  try {
    const res = await getMyPredictions({ page: predPage.value, page_size: predPageSize.value })
    if (res.code === 200 && res.data) {
      predictions.value = res.data.data || []
      predTotal.value = res.data.total || 0
    }
  } catch (error) {
    console.error('获取预测记录失败:', error)
  } finally {
    loadingPreds.value = false
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该预测记录？', '提示', { type: 'warning' })
    await deletePrediction(id)
    ElMessage.success('已删除')
    fetchPredictions()
  } catch { /* cancelled */ }
}

onMounted(() => {
  fetchPredictions()
})
</script>

<style scoped>
.profile-page { width: 100%; max-width: 1000px; margin: 0 auto; }
.profile-card { margin-bottom: 20px; }
.history-card { margin-top: 20px; }
.card-header { display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 16px; }
.pagination-container { margin-top: 20px; display: flex; justify-content: flex-end; }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/views/Profile.vue
git commit -m "feat: add profile page with prediction history"
```

---

## Task 13: Frontend Admin Pages

**Files:**
- Create: `frontend/src/views/admin/UserManage.vue`
- Create: `frontend/src/views/admin/PredManage.vue`

- [ ] **Step 1: Create UserManage.vue**

Create `frontend/src/views/admin/UserManage.vue`:

```vue
<template>
  <div class="admin-page">
    <el-card>
      <template #header>
        <div class="card-header"><span>用户管理</span></div>
      </template>
      <el-table :data="users" stripe v-loading="loading" style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户名" width="150" />
        <el-table-column prop="role" label="角色" width="100">
          <template #default="{ row }">
            <el-tag :type="row.role === 'admin' ? 'danger' : 'info'">{{ row.role === 'admin' ? '管理员' : '用户' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180" />
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button size="small" @click="openEditDialog(row)">编辑</el-button>
            <el-button type="danger" size="small" @click="handleDelete(row)" :disabled="row.role === 'admin'">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchUsers"
          @current-change="fetchUsers"
        />
      </div>
    </el-card>

    <!-- Edit Dialog -->
    <el-dialog v-model="editDialogVisible" title="编辑用户" width="400px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="editForm.username" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="editForm.password" type="password" placeholder="不修改留空" show-password />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="editForm.role">
            <el-option label="普通用户" value="user" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSaveEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getUsers, updateUser, deleteUser } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'

const loading = ref(false)
const users = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const editDialogVisible = ref(false)
const editForm = reactive({ id: null, username: '', password: '', role: 'user' })

const fetchUsers = async () => {
  loading.value = true
  try {
    const res = await getUsers({ page: page.value, page_size: pageSize.value })
    if (res.code === 200 && res.data) {
      users.value = res.data.data || []
      total.value = res.data.total || 0
    }
  } catch (error) {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

const openEditDialog = (row) => {
  editForm.id = row.id
  editForm.username = row.username
  editForm.password = ''
  editForm.role = row.role
  editDialogVisible.value = true
}

const handleSaveEdit = async () => {
  const data = { username: editForm.username, role: editForm.role }
  if (editForm.password) data.password = editForm.password
  try {
    await updateUser(editForm.id, data)
    ElMessage.success('已更新')
    editDialogVisible.value = false
    fetchUsers()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '更新失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除用户 "${row.username}"？`, '警告', { type: 'warning' })
    await deleteUser(row.id)
    ElMessage.success('已删除')
    fetchUsers()
  } catch { /* cancelled */ }
}

onMounted(() => fetchUsers())
</script>

<style scoped>
.admin-page { width: 100%; }
.card-header { font-weight: 600; font-size: 16px; }
.pagination-container { margin-top: 20px; display: flex; justify-content: flex-end; }
</style>
```

- [ ] **Step 2: Create PredManage.vue**

Create `frontend/src/views/admin/PredManage.vue`:

```vue
<template>
  <div class="admin-page">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>预测记录管理</span>
          <el-button type="primary" size="small" @click="fetchData" :loading="loading">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </template>
      <el-table :data="records" stripe v-loading="loading" style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户" width="100" />
        <el-table-column prop="region" label="地区" width="80" />
        <el-table-column prop="area" label="面积(㎡)" width="90" />
        <el-table-column prop="floor_count" label="楼层" width="70" />
        <el-table-column prop="room_num" label="户型" width="70" />
        <el-table-column prop="renovation" label="装修" width="80" />
        <el-table-column prop="predicted_price" label="预测价(万元)" width="120">
          <template #default="{ row }">
            <span style="color: #F56C6C; font-weight: bold;">{{ row.predicted_price }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="时间" width="170" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button type="danger" size="small" link @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAllPredictions, deletePrediction } from '@/api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'

const loading = ref(false)
const records = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const fetchData = async () => {
  loading.value = true
  try {
    const res = await getAllPredictions({ page: page.value, page_size: pageSize.value })
    if (res.code === 200 && res.data) {
      records.value = res.data.data || []
      total.value = res.data.total || 0
    }
  } catch (error) {
    ElMessage.error('获取记录失败')
  } finally {
    loading.value = false
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该记录？', '提示', { type: 'warning' })
    await deletePrediction(id)
    ElMessage.success('已删除')
    fetchData()
  } catch { /* cancelled */ }
}

onMounted(() => fetchData())
</script>

<style scoped>
.admin-page { width: 100%; }
.card-header { display: flex; justify-content: space-between; align-items: center; font-weight: 600; font-size: 16px; }
.pagination-container { margin-top: 20px; display: flex; justify-content: flex-end; }
</style>
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/views/admin/UserManage.vue frontend/src/views/admin/PredManage.vue
git commit -m "feat: add admin user management and prediction record management pages"
```

---

## Task 14: Frontend ChartPanel Expansion

**Files:**
- Modify: `frontend/src/components/ChartPanel.vue`

- [ ] **Step 1: Add new chart type renderers to ChartPanel.vue**

In `frontend/src/components/ChartPanel.vue`, extend the `chartOption` computed property's `switch` block. Add these new cases **before** the `default` case:

```javascript
case 'radar':
  return {
    tooltip: { trigger: 'item' },
    radar: {
      indicator: data.indicators || [],
      shape: 'circle'
    },
    series: [{
      type: 'radar',
      data: [{ value: data.values || [], name: props.chartData.title }],
      areaStyle: { opacity: 0.2 }
    }]
  }

case 'scatterWithLine':
  return {
    ...baseOption,
    xAxis: { type: 'value', name: data.xAxisName || '', scale: true },
    yAxis: { type: 'value', name: data.yAxisName || '', scale: true },
    series: [
      {
        type: 'scatter',
        data: data.scatter || [],
        symbolSize: 6,
        itemStyle: { color: 'rgba(64, 158, 255, 0.5)' }
      },
      {
        type: 'line',
        data: data.regression || [],
        smooth: false,
        lineStyle: { color: '#F56C6C', width: 2 },
        symbol: 'none',
        tooltip: { show: false }
      }
    ]
  }

case 'heatmap':
  return {
    tooltip: { position: 'top' },
    grid: { left: '15%', right: '10%', bottom: '15%', top: '5%' },
    xAxis: { type: 'category', data: data.xAxis || [], splitArea: { show: true } },
    yAxis: { type: 'category', data: data.yAxis || [], splitArea: { show: true } },
    visualMap: { min: 0, max: data.max || 100, calculable: true, orient: 'horizontal', left: 'center', bottom: '0%' },
    series: [{
      type: 'heatmap',
      data: data.data || [],
      label: { show: true },
      emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0, 0, 0, 0.5)' } }
    }]
  }

case 'boxplot':
  return {
    ...baseOption,
    tooltip: { trigger: 'item', axisPointer: { type: 'shadow' } },
    xAxis: { type: 'category', data: data.xAxis || [] },
    yAxis: { type: 'value', name: '单价(元/平)' },
    series: [
      { type: 'boxplot', data: data.boxData || [] },
      { type: 'scatter', data: data.outliers || [], symbolSize: 5, itemStyle: { color: '#F56C6C' } }
    ]
  }

case 'treemap':
  return {
    tooltip: { trigger: 'item' },
    series: [{
      type: 'treemap',
      data: data.children || [],
      roam: false,
      label: { show: true, formatter: '{b}: {c}' },
      itemStyle: { borderColor: '#fff', borderWidth: 2, gapWidth: 2 }
    }]
  }

case 'funnel':
  return {
    tooltip: { trigger: 'item', formatter: '{b}: {c}' },
    series: [{
      type: 'funnel',
      left: '10%',
      top: 20,
      bottom: 20,
      width: '80%',
      data: data.data || [],
      label: { show: true, position: 'inside' },
      itemStyle: { borderColor: '#fff', borderWidth: 1 }
    }]
  }

case 'sunburst':
  return {
    tooltip: { trigger: 'item' },
    series: [{
      type: 'sunburst',
      data: data.data || [],
      radius: ['15%', '90%'],
      label: { rotate: 'radial', fontSize: 11 }
    }]
  }

case 'gauge':
  return {
    series: [{
      type: 'gauge',
      detail: { formatter: '{value}', fontSize: 20 },
      data: [{ value: data.value || 0, name: data.name || '' }],
      max: data.max || 200000,
      axisLine: {
        lineStyle: {
          width: 15,
          color: [[0.3, '#67C23A'], [0.7, '#E6A23C'], [1, '#F56C6C']]
        }
      }
    }]
  }

case 'multiLine':
  return {
    ...baseOption,
    tooltip: { trigger: 'axis' },
    legend: { data: (data.series || []).map(s => s.name) },
    xAxis: { type: 'category', data: data.xAxis || [] },
    yAxis: { type: 'value' },
    series: (data.series || []).map((s, i) => ({
      type: 'line',
      name: s.name,
      data: s.data,
      smooth: true
    }))
  }
```

Also update the `baseOption` tooltip to check for more types. Change:
```javascript
tooltip: {
  trigger: type === 'scatter' ? 'item' : 'axis'
}
```
to:
```javascript
tooltip: {
  trigger: ['scatter', 'scatterWithLine', 'boxplot', 'pie', 'radar', 'treemap', 'funnel', 'sunburst', 'gauge'].includes(type) ? 'item' : 'axis'
}
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/components/ChartPanel.vue
git commit -m "feat: add 9 new chart type renderers to ChartPanel (radar, heatmap, boxplot, treemap, funnel, sunburst, gauge, scatterWithLine, multiLine)"
```

---

## Task 15: Frontend Charts.vue Data Adapter Fix

**Files:**
- Modify: `frontend/src/views/Charts.vue`

- [ ] **Step 1: Fix Charts.vue data adapter for new chart types**

The existing `Charts.vue` has a data adapter that converts `series[0].data` into `yAxis` format. This will **corrupt** the new chart types (multiLine, radar, heatmap, boxplot, treemap, funnel, sunburst, gauge, scatterWithLine). Update the adapter to only transform the old chart types.

In `frontend/src/views/Charts.vue`, replace the `fetchCharts` function's data transformation block:

Replace this:
```javascript
// 转换数据格式：将 series[0].data 转换为 yAxis
charts.value = rawCharts.map(chart => {
  const data = chart.data || {}
  // 如果有 series 格式，转换为 yAxis 格式
  if (data.series && data.series[0] && data.series[0].data) {
    return {
      ...chart,
      data: {
        ...data,
        yAxis: data.series[0].data,
        values: data.series[0].data
      }
    }
  }
  return chart
})
```

With this:
```javascript
// Only transform legacy chart types (bar, horizontalBar, line, histogram)
const legacyTypes = ['bar', 'horizontalBar', 'line', 'histogram']
charts.value = rawCharts.map(chart => {
  if (legacyTypes.includes(chart.type)) {
    const data = chart.data || {}
    if (data.series && data.series[0] && data.series[0].data) {
      return {
        ...chart,
        data: {
          ...data,
          yAxis: data.series[0].data,
          values: data.series[0].data
        }
      }
    }
  }
  return chart
})
```

Also update the import to use the named API function:
```javascript
import { getCharts } from '@/api'
```

And change `api.get('/charts')` to `getCharts()` in the `fetchCharts` function.

- [ ] **Step 2: Commit**

```bash
git add frontend/src/views/Charts.vue
git commit -m "fix: update Charts.vue data adapter to handle new chart types"
```

---

## Task 16: Integration Testing & Verification

- [ ] **Step 1: Start backend server**

Run: `cd E:/house_predict/backend && python -m uvicorn main:app --reload --port 8000`

Verify:
- Console shows "Default admin created" (first run) or "Database initialized"
- `http://localhost:8000/health` returns `{"status": "healthy"}`

- [ ] **Step 2: Test auth endpoints**

Run: `curl -X POST http://localhost:8000/api/auth/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"admin123\"}"`

Expected: JSON with `token` field

- [ ] **Step 3: Test protected predict endpoint**

Save the token from step 2, then:
```bash
curl -X POST http://localhost:8000/api/predict -H "Content-Type: application/json" -H "Authorization: Bearer <TOKEN>" -d "{\"region\":\"朝阳\",\"area\":80,\"floor_count\":12,\"room_num\":2,\"renovation\":\"精装\"}"
```

Expected: JSON with `predicted_price` and `record_id`

- [ ] **Step 4: Start frontend dev server**

Run: `cd E:/house_predict/frontend && npm run dev`

Verify:
- Login page loads at `/login`
- Can register a new user
- Can login with admin/admin123
- Sidebar shows conditional menus (predict, profile, admin)
- Charts page shows all 14 charts
- Admin can manage users
- Profile shows prediction history

- [ ] **Step 5: Final commit**

```bash
git add -A
git commit -m "chore: integration verification complete"
```
