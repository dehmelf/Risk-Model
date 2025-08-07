"""Market data endpoints"""
from fastapi import APIRouter, Query, Depends
from typing import List
from datetime import date

from core.data_manager import DataManager
from config.settings import Settings

router = APIRouter()
settings = Settings()
data_manager = DataManager(settings)

@router.get("/prices")
async def get_price_history(
    tickers: List[str] = Query(..., description="Comma-separated list of tickers"),
    period: str = "1y",
    interval: str = "1d",
):
    """Fetch historical adjusted close prices"""
    df = await data_manager.get_price_history(tickers, period, interval)
    return {
        "tickers": tickers,
        "period": period,
        "interval": interval,
        "prices": df.reset_index().to_dict(orient="list"),
    }
