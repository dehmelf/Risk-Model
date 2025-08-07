"""Factor model endpoints"""
from fastapi import APIRouter, Body
from typing import Dict
import pandas as pd

from core.risk_engine import RiskEngine

router = APIRouter()
_engine = RiskEngine(None)
_engine.models_loaded = True

@router.post("/exposures")
async def factor_exposures(payload: Dict = Body(...)):
    holdings = pd.DataFrame(payload.get("holdings", []))
    prices = pd.DataFrame(payload.get("prices", {}))
    return _engine.calculate_factor_exposures(holdings, prices)
