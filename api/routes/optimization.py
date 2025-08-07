"""Portfolio optimization endpoints"""
from fastapi import APIRouter, Body
from typing import Dict
import pandas as pd

from core.risk_engine import RiskEngine

router = APIRouter()
_engine = RiskEngine(None)
_engine.models_loaded = True

@router.post("/optimize")
async def optimize_portfolio(payload: Dict = Body(...)):
    """Optimize portfolio weights under supplied constraints"""
    holdings = pd.DataFrame(payload.get("holdings", []))
    prices = pd.DataFrame(payload.get("prices", {}))
    constraints = payload.get("constraints", {})
    return _engine.optimize_portfolio(holdings, prices, constraints)

