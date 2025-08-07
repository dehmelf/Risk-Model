"""Volatility forecast endpoints"""
from fastapi import APIRouter, Body
from typing import Dict
import pandas as pd

from core.risk_engine import RiskEngine

router = APIRouter()
_engine = RiskEngine(None)
_engine.models_loaded = True

@router.post("/forecast")
async def volatility_forecast(payload: Dict = Body(...)):
    prices = pd.DataFrame(payload.get("prices", {}))
    model = payload.get("model", "GARCH")
    return _engine.calculate_volatility_forecast(prices, model)
