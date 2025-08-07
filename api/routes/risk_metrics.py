"""Risk metric endpoints"""
from fastapi import APIRouter, Body
from typing import Dict
import pandas as pd

from core.risk_engine import RiskEngine

router = APIRouter()
# In reality you'd use dependency injection
_dummy_engine = RiskEngine(None)
_dummy_engine.models_loaded = True  # mark ready

@router.post("/portfolio")
async def portfolio_risk(payload: Dict = Body(...)):
    """Compute portfolio risk metrics"""
    holdings = pd.DataFrame(payload.get("holdings", []))
    prices = pd.DataFrame(payload.get("prices", {}))
    result = _dummy_engine.calculate_portfolio_metrics(holdings, prices)
    return result
