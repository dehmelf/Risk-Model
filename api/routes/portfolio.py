"""Portfolio endpoints"""
from fastapi import APIRouter, Depends
from typing import List, Dict
import pandas as pd

router = APIRouter()

# Dummy in-memory holdings for illustration
_DUMMY_HOLDINGS = pd.DataFrame(
    [
        {"ticker": "AAPL", "shares": 100, "last_price": 190.5, "market_value": 19050},
        {"ticker": "MSFT", "shares": 50, "last_price": 330.0, "market_value": 16500},
        {"ticker": "GOOGL", "shares": 20, "last_price": 132.0, "market_value": 2640},
    ]
)

@router.get("/holdings", response_model=List[Dict])
async def get_holdings():
    """Return current portfolio holdings"""
    return _DUMMY_HOLDINGS.to_dict(orient="records")
