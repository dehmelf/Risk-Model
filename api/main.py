"""
Risk Model API - Main FastAPI Application
"""
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List, Optional
from datetime import datetime, date
import asyncio

from api.routes import (
    portfolio_router,
    market_data_router,
    risk_metrics_router,
    factor_model_router,
    volatility_router,
    optimization_router
)
from core.risk_engine import RiskEngine
from core.data_manager import DataManager
from config.settings import Settings

# Initialize FastAPI app
app = FastAPI(
    title="Portfolio Risk Management API",
    description="Comprehensive risk modeling and portfolio analytics",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core components
settings = Settings()
data_manager = DataManager(settings)
risk_engine = RiskEngine(data_manager)

# Include routers
app.include_router(portfolio_router, prefix="/api/portfolio", tags=["Portfolio"])
app.include_router(market_data_router, prefix="/api/market", tags=["Market Data"])
app.include_router(risk_metrics_router, prefix="/api/risk", tags=["Risk Metrics"])
app.include_router(factor_model_router, prefix="/api/factors", tags=["Factor Models"])
app.include_router(volatility_router, prefix="/api/volatility", tags=["Volatility"])
app.include_router(optimization_router, prefix="/api/optimize", tags=["Optimization"])

@app.on_event("startup")
async def startup_event():
    """Initialize connections and load data on startup"""
    await data_manager.initialize()
    await risk_engine.load_models()
    print("Risk Model API started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup connections on shutdown"""
    await data_manager.cleanup()
    print("Risk Model API shut down")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Portfolio Risk Management API",
        "version": "1.0.0",
        "status": "operational",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": await data_manager.check_connection(),
        "risk_engine": risk_engine.is_ready(),
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
