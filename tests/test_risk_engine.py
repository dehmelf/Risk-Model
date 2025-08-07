# tests for risk engine
import pandas as pd
from core.risk_engine import RiskEngine

def sample_data():
    holdings = pd.DataFrame([
        {"ticker": "AAPL", "shares": 100, "last_price": 190.0, "market_value": 19000},
        {"ticker": "MSFT", "shares": 50, "last_price": 330.0, "market_value": 16500},
    ])
    dates = pd.date_range("2023-01-01", periods=10)
    prices = pd.DataFrame({
        "AAPL": 190 + pd.Series(range(10)),
        "MSFT": 330 + pd.Series(range(10))*2,
    }, index=dates)
    return holdings, prices

def test_portfolio_metrics():
    engine = RiskEngine(None)
    engine.models_loaded = True
    holdings, prices = sample_data()
    metrics = engine.calculate_portfolio_metrics(holdings, prices)
    assert "portfolio_volatility" in metrics
    assert metrics["portfolio_volatility"] > 0

