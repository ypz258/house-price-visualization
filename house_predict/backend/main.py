from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Beijing Housing Price Analysis API",
    description="API for analyzing and predicting Beijing housing prices",
    version="1.0.0"
)

# CORS middleware - allow all origins for development
# Note: allow_credentials=False when using wildcard origins for security
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,  # Must be False when allow_origins=["*"]
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from routers.houses import router as houses_router
from routers.predict import router as predict_router
from routers.charts import router as charts_router
from routers.stats import router as stats_router
from routers.auth import router as auth_router
from routers.users import router as users_router
from routers.predictions import router as predictions_router
from routers.valuation import router as valuation_router
from database import init_db

# Include routers
app.include_router(houses_router)
app.include_router(predict_router)
app.include_router(charts_router)
app.include_router(stats_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(predictions_router)
app.include_router(valuation_router)


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/")
async def root():
    """Root endpoint returning welcome message."""
    return {
        "message": "Welcome to Beijing Housing Price Analysis API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
