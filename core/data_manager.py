"""DataManager - Handles database and external data sources"""
from __future__ import annotations

import asyncio
from typing import Any
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker, Session

import pandas as pd
import yfinance as yf

from config.settings import Settings

class DataManager:
    """Class responsible for DB connections and market data retrieval"""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.engine: Engine | None = None
        self.SessionLocal: sessionmaker | None = None

    async def initialize(self) -> None:
        """Create DB engine and test connection"""
        self.engine = create_engine(self.settings.database_url, future=True, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        await self._test_connection()

    async def _test_connection(self) -> None:
        if not self.engine:
            return
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
        except SQLAlchemyError as exc:
            print("[DataManager] Database connection failed:", exc)
            raise

    async def cleanup(self) -> None:
        if self.engine:
            self.engine.dispose()

    async def check_connection(self) -> bool:
        return self.engine is not None

    # ---------------- Market data helpers -----------------
    async def get_price_history(self, tickers: list[str], period: str = "1y", interval: str = "1d") -> pd.DataFrame:
        loop = asyncio.get_event_loop()
        df = await loop.run_in_executor(None, lambda: yf.download(tickers=tickers, period=period, interval=interval, group_by="ticker", auto_adjust=True, threads=True))
        # Flatten multi-index columns if multiple tickers
        if isinstance(df.columns, pd.MultiIndex):
            df = df.swaplevel(axis=1).sort_index(axis=1)
            close_df = df.loc[:, pd.IndexSlice[:, "Close"]]
            close_df.columns = close_df.columns.droplevel(1)
            return close_df
        else:
            return df[["Close"]].rename(columns={"Close": tickers[0]})
