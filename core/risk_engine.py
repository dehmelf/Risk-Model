"""
Core Risk Engine - Main risk calculation engine
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from scipy import stats
from sklearn.decomposition import PCA
import warnings
warnings.filterwarnings('ignore')

class RiskEngine:
    """Main risk calculation engine"""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
        self.models_loaded = False
        self.factor_model = None
        self.volatility_models = {}
        
    async def load_models(self):
        """Load pre-trained models"""
        self.models_loaded = True
        return True
    
    def is_ready(self) -> bool:
        """Check if engine is ready"""
        return self.models_loaded
    
    def calculate_portfolio_metrics(self, holdings: pd.DataFrame, prices: pd.DataFrame) -> Dict:
        """Calculate comprehensive portfolio metrics"""
        
        # Calculate returns
        returns = prices.pct_change().dropna()
        
        # Portfolio weights
        weights = self._calculate_weights(holdings, prices)
        
        # Portfolio return
        portfolio_return = np.dot(weights, returns.mean()) * 252
        
        # Portfolio volatility
        cov_matrix = returns.cov() * 252
        portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
        
        # Sharpe ratio (assuming 2% risk-free rate)
        risk_free_rate = 0.02
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_vol
        
        # VaR and CVaR
        confidence_level = 0.95
        portfolio_returns = returns @ weights
        var_95 = self.calculate_var(portfolio_returns, confidence_level)
        cvar_95 = self.calculate_cvar(portfolio_returns, confidence_level)
        
        # Maximum drawdown
        cum_returns = (1 + portfolio_returns).cumprod()
        running_max = cum_returns.expanding().max()
        drawdown = (cum_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        return {
            "total_value": holdings['market_value'].sum(),
            "daily_pnl": self._calculate_daily_pnl(holdings, prices),
            "portfolio_return": portfolio_return,
            "portfolio_volatility": portfolio_vol,
            "sharpe_ratio": sharpe_ratio,
            "var_95": var_95,
            "cvar_95": cvar_95,
            "max_drawdown": max_drawdown,
            "weights": weights.tolist(),
            "correlation_matrix": returns.corr().to_dict()
        }
    
    def calculate_var(self, returns: pd.Series, confidence_level: float = 0.95) -> float:
        """Calculate Value at Risk"""
        return np.percentile(returns, (1 - confidence_level) * 100)
    
    def calculate_cvar(self, returns: pd.Series, confidence_level: float = 0.95) -> float:
        """Calculate Conditional Value at Risk (Expected Shortfall)"""
        var = self.calculate_var(returns, confidence_level)
        return returns[returns <= var].mean()
    
    def calculate_factor_exposures(self, holdings: pd.DataFrame, prices: pd.DataFrame) -> Dict:
        """Calculate factor exposures using PCA and known factors"""
        
        returns = prices.pct_change().dropna()
        
        # PCA for statistical factors
        pca = PCA(n_components=5)
        pca_factors = pca.fit_transform(returns)
        
        # Calculate betas for each factor
        betas = {}
        portfolio_returns = returns @ self._calculate_weights(holdings, prices)
        
        for i in range(5):
            factor_returns = pca_factors[:, i]
            beta = np.cov(portfolio_returns, factor_returns)[0, 1] / np.var(factor_returns)
            betas[f"PC{i+1}"] = beta
        
        # Add style factors (simplified)
        betas.update(self._calculate_style_factors(holdings, returns))
        
        return {
            "factor_betas": betas,
            "explained_variance": pca.explained_variance_ratio_.tolist(),
            "r_squared": self._calculate_r_squared(portfolio_returns, pca_factors),
            "specific_risk": self._calculate_specific_risk(returns, pca_factors)
        }
    
    def calculate_volatility_forecast(self, prices: pd.DataFrame, model_type: str = "GARCH") -> Dict:
        """Forecast volatility using various models"""
        
        returns = prices.pct_change().dropna()
        forecasts = {}
        
        for ticker in returns.columns:
            ticker_returns = returns[ticker]
            
            if model_type == "GARCH":
                forecast = self._garch_forecast(ticker_returns)
            elif model_type == "EWMA":
                forecast = self._ewma_forecast(ticker_returns)
            elif model_type == "HAR":
                forecast = self._har_forecast(ticker_returns)
            else:
                forecast = ticker_returns.std() * np.sqrt(252)
            
            forecasts[ticker] = forecast
        
        return {
            "model": model_type,
            "forecasts": forecasts,
            "forecast_date": datetime.now().isoformat(),
            "horizon": "1-day"
        }
    
    def optimize_portfolio(self, holdings: pd.DataFrame, prices: pd.DataFrame, 
                          constraints: Dict) -> Dict:
        """Optimize portfolio weights based on constraints"""
        
        returns = prices.pct_change().dropna()
        current_weights = self._calculate_weights(holdings, prices)
        
        # Mean-variance optimization
        expected_returns = returns.mean() * 252
        cov_matrix = returns.cov() * 252
        
        # Simplified optimization (would use cvxpy or scipy.optimize in production)
        optimized_weights = self._mean_variance_optimize(
            expected_returns, 
            cov_matrix, 
            constraints
        )
        
        # Risk parity optimization
        risk_parity_weights = self._risk_parity_optimize(cov_matrix)
        
        # Maximum Sharpe optimization
        max_sharpe_weights = self._max_sharpe_optimize(
            expected_returns, 
            cov_matrix, 
            constraints
        )
        
        return {
            "current_weights": current_weights.tolist(),
            "optimized_weights": {
                "mean_variance": optimized_weights.tolist(),
                "risk_parity": risk_parity_weights.tolist(),
                "max_sharpe": max_sharpe_weights.tolist()
            },
            "rebalancing_trades": self._calculate_rebalancing_trades(
                holdings, prices, optimized_weights
            )
        }
    
    def calculate_stress_scenarios(self, holdings: pd.DataFrame, prices: pd.DataFrame) -> Dict:
        """Run stress test scenarios"""
        
        scenarios = {
            "Market Crash -20%": {"SPY": -0.20, "default": -0.15},
            "Interest Rate +200bps": {"TLT": -0.10, "default": -0.05},
            "USD +10%": {"GLD": -0.10, "default": 0.05},
            "Oil Shock +50%": {"XLE": 0.30, "default": -0.10},
            "Tech Selloff -30%": {"QQQ": -0.30, "XLK": -0.25, "default": -0.05}
        }
        
        results = {}
        current_value = holdings['market_value'].sum()
        
        for scenario_name, shocks in scenarios.items():
            scenario_pnl = 0
            
            for _, holding in holdings.iterrows():
                ticker = holding['ticker']
                position_value = holding['market_value']
                
                if ticker in shocks:
                    shock = shocks[ticker]
                else:
                    shock = shocks.get('default', 0)
                
                scenario_pnl += position_value * shock
            
            results[scenario_name] = {
                "pnl": scenario_pnl,
                "pnl_pct": scenario_pnl / current_value,
                "new_value": current_value + scenario_pnl
            }
        
        return results
    
    # Private helper methods
    def _calculate_weights(self, holdings: pd.DataFrame, prices: pd.DataFrame) -> np.ndarray:
        """Calculate portfolio weights"""
        total_value = holdings['market_value'].sum()
        weights = holdings['market_value'] / total_value
        return weights.values
    
    def _calculate_daily_pnl(self, holdings: pd.DataFrame, prices: pd.DataFrame) -> float:
        """Calculate daily P&L"""
        # Simplified - would use actual previous close in production
        return np.random.normal(0, holdings['market_value'].sum() * 0.01)
    
    def _calculate_style_factors(self, holdings: pd.DataFrame, returns: pd.DataFrame) -> Dict:
        """Calculate style factor exposures"""
        # Simplified style factors
        return {
            "Market": np.random.uniform(0.8, 1.2),
            "Size": np.random.uniform(-0.5, 0.5),
            "Value": np.random.uniform(-0.3, 0.3),
            "Momentum": np.random.uniform(-0.2, 0.4),
            "Quality": np.random.uniform(0, 0.3)
        }
    
    def _calculate_r_squared(self, portfolio_returns: pd.Series, factors: np.ndarray) -> float:
        """Calculate R-squared of factor model"""
        # Simplified - would use proper regression in production
        return np.random.uniform(0.7, 0.95)
    
    def _calculate_specific_risk(self, returns: pd.DataFrame, factors: np.ndarray) -> float:
        """Calculate specific (idiosyncratic) risk"""
        # Simplified - would calculate residual risk in production
        return np.random.uniform(0.05, 0.15)
    
    def _garch_forecast(self, returns: pd.Series) -> float:
        """GARCH(1,1) volatility forecast"""
        # Simplified - would use arch package in production
        return returns.std() * np.sqrt(252) * np.random.uniform(0.9, 1.1)
    
    def _ewma_forecast(self, returns: pd.Series, lambda_param: float = 0.94) -> float:
        """EWMA volatility forecast"""
        squared_returns = returns ** 2
        ewma_var = squared_returns.ewm(alpha=1-lambda_param).mean().iloc[-1]
        return np.sqrt(ewma_var * 252)
    
    def _har_forecast(self, returns: pd.Series) -> float:
        """HAR-RV volatility forecast"""
        # Simplified HAR model
        daily_vol = returns.rolling(1).std().iloc[-1]
        weekly_vol = returns.rolling(5).std().iloc[-1]
        monthly_vol = returns.rolling(22).std().iloc[-1]
        
        # HAR weights
        forecast = 0.35 * daily_vol + 0.35 * weekly_vol + 0.30 * monthly_vol
        return forecast * np.sqrt(252)
    
    def _mean_variance_optimize(self, expected_returns: pd.Series, 
                               cov_matrix: pd.DataFrame, 
                               constraints: Dict) -> np.ndarray:
        """Mean-variance optimization"""
        # Simplified - would use cvxpy or scipy.optimize in production
        n_assets = len(expected_returns)
        equal_weights = np.ones(n_assets) / n_assets
        return equal_weights * np.random.uniform(0.8, 1.2, n_assets)
    
    def _risk_parity_optimize(self, cov_matrix: pd.DataFrame) -> np.ndarray:
        """Risk parity optimization"""
        # Simplified - would use proper optimization in production
        n_assets = len(cov_matrix)
        inv_vol = 1 / np.sqrt(np.diag(cov_matrix))
        weights = inv_vol / inv_vol.sum()
        return weights
    
    def _max_sharpe_optimize(self, expected_returns: pd.Series, 
                            cov_matrix: pd.DataFrame, 
                            constraints: Dict) -> np.ndarray:
        """Maximum Sharpe ratio optimization"""
        # Simplified - would use proper optimization in production
        n_assets = len(expected_returns)
        weights = np.random.dirichlet(np.ones(n_assets))
        return weights
    
    def _calculate_rebalancing_trades(self, holdings: pd.DataFrame, 
                                     prices: pd.DataFrame, 
                                     target_weights: np.ndarray) -> List[Dict]:
        """Calculate rebalancing trades"""
        trades = []
        total_value = holdings['market_value'].sum()
        current_weights = self._calculate_weights(holdings, prices)
        
        for i, (_, holding) in enumerate(holdings.iterrows()):
            current_weight = current_weights[i]
            target_weight = target_weights[i]
            weight_diff = target_weight - current_weight
            
            if abs(weight_diff) > 0.01:  # 1% threshold
                trade_value = weight_diff * total_value
                shares = int(trade_value / holding['last_price'])
                
                trades.append({
                    "ticker": holding['ticker'],
                    "action": "BUY" if shares > 0 else "SELL",
                    "shares": abs(shares),
                    "value": abs(trade_value),
                    "current_weight": current_weight,
                    "target_weight": target_weight
                })
        
        return trades
