from decimal import Decimal
import numpy as np
import pandas as pd
from typing import List, Dict, Any
from datetime import datetime, timedelta
from django.db.models import Sum, F, Window
from django.db.models.functions import Coalesce
from core.models import Portfolio, Holding, Transaction, HistoricalPrice

class PortfolioAnalytics:
    def __init__(self, portfolio: Portfolio):
        self.portfolio = portfolio
        
    def get_portfolio_value_history(self, start_date: datetime, end_date: datetime) -> pd.DataFrame:
        """Calculate daily portfolio values over time"""
        holdings = self.portfolio.holdings.all()
        value_history = []
        
        for holding in holdings:
            prices = holding.asset.historical_prices.filter(
                date__range=[start_date, end_date]
            ).values('date', 'close_price')
            
            for price in prices:
                value_history.append({
                    'date': price['date'],
                    'value': price['close_price'] * holding.quantity,
                    'asset': holding.asset.symbol
                })
        
        df = pd.DataFrame(value_history)
        if not df.empty:
            df_pivot = df.pivot(index='date', columns='asset', values='value').fillna(0)
            df_pivot['total_value'] = df_pivot.sum(axis=1)
            return df_pivot
        return pd.DataFrame()
    
    def calculate_returns(self, timeframe: str = '1Y') -> Dict[str, Any]:
        """Calculate various return metrics"""
        end_date = datetime.now()
        if timeframe == '1M':
            start_date = end_date - timedelta(days=30)
        elif timeframe == '3M':
            start_date = end_date - timedelta(days=90)
        elif timeframe == '6M':
            start_date = end_date - timedelta(days=180)
        else:  # 1Y
            start_date = end_date - timedelta(days=365)
        
        value_history = self.get_portfolio_value_history(start_date, end_date)
        if value_history.empty:
            return {
                'total_return': 0,
                'annualized_return': 0,
                'volatility': 0
            }
        
        total_values = value_history['total_value']
        daily_returns = total_values.pct_change().dropna()
        
        total_return = (total_values.iloc[-1] / total_values.iloc[0]) - 1
        annualized_return = (1 + total_return) ** (365 / len(daily_returns)) - 1
        volatility = daily_returns.std() * np.sqrt(252)  # Annualized volatility
        
        return {
            'total_return': float(total_return),
            'annualized_return': float(annualized_return),
            'volatility': float(volatility)
        }
    
    def calculate_risk_metrics(self) -> Dict[str, float]:
        """Calculate risk metrics including Sharpe Ratio and Beta"""
        # Assuming risk-free rate of 2%
        risk_free_rate = 0.02
        
        # Get daily returns
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        value_history = self.get_portfolio_value_history(start_date, end_date)
        
        if value_history.empty:
            return {
                'sharpe_ratio': 0,
                'sortino_ratio': 0,
                'max_drawdown': 0
            }
        
        daily_returns = value_history['total_value'].pct_change().dropna()
        
        # Calculate Sharpe Ratio
        excess_returns = daily_returns - risk_free_rate/252
        sharpe_ratio = np.sqrt(252) * excess_returns.mean() / daily_returns.std()
        
        # Calculate Sortino Ratio (using only negative returns for denominator)
        negative_returns = daily_returns[daily_returns < 0]
        sortino_ratio = np.sqrt(252) * excess_returns.mean() / negative_returns.std()
        
        # Calculate Maximum Drawdown
        cumulative_returns = (1 + daily_returns).cumprod()
        rolling_max = cumulative_returns.expanding().max()
        drawdowns = cumulative_returns/rolling_max - 1
        max_drawdown = drawdowns.min()
        
        return {
            'sharpe_ratio': float(sharpe_ratio),
            'sortino_ratio': float(sortino_ratio),
            'max_drawdown': float(max_drawdown)
        }
    
    def get_asset_allocation(self) -> Dict[str, float]:
        """Calculate current asset allocation"""
        holdings = self.portfolio.holdings.all()
        total_value = self.portfolio.get_total_value()
        
        if total_value == 0:
            return {}
        
        allocation = {}
        for holding in holdings:
            asset_value = holding.get_current_value()
            allocation[holding.asset.symbol] = float(asset_value / total_value)
        
        return allocation
    
    def get_performance_attribution(self, start_date: datetime) -> List[Dict[str, Any]]:
        """Calculate performance attribution by asset"""
        holdings = self.portfolio.holdings.all()
        attribution = []
        
        for holding in holdings:
            start_price = holding.asset.historical_prices.filter(
                date__gte=start_date
            ).order_by('date').first()
            
            if start_price:
                current_price = holding.asset.current_price or start_price.close_price
                price_return = (current_price - start_price.close_price) / start_price.close_price
                contribution = price_return * (holding.get_current_value() / self.portfolio.get_total_value())
                
                attribution.append({
                    'asset': holding.asset.symbol,
                    'price_return': float(price_return),
                    'weight': float(holding.get_current_value() / self.portfolio.get_total_value()),
                    'contribution': float(contribution)
                })
        
        return attribution