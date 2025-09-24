from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db.models import Sum, F, FloatField
from decimal import Decimal


class Portfolio(models.Model):
    name = models.CharField(max_length=100)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.owner.username}"
    
    def get_total_value(self):
        """Calculate total portfolio value based on current asset prices"""
        return sum(holding.get_current_value() for holding in self.holdings.all())
    
    def get_performance(self, timeframe='1Y'):
        """Calculate portfolio performance over a given timeframe"""
        from .analytics import PortfolioAnalytics
        from datetime import datetime, timedelta
        
        analytics = PortfolioAnalytics(self)
        end_date = datetime.now().date()
        
        if timeframe == '1M':
            start_date = end_date - timedelta(days=30)
        elif timeframe == '3M':
            start_date = end_date - timedelta(days=90)
        elif timeframe == '6M':
            start_date = end_date - timedelta(days=180)
        else:
            start_date = end_date - timedelta(days=365)
            timeframe = '1Y'
        
        # Get basic portfolio statistics
        returns = analytics.calculate_returns(timeframe)
        risk_metrics = analytics.calculate_risk_metrics()
        asset_allocation = analytics.get_asset_allocation()
        attribution = analytics.get_performance_attribution(start_date)
        
        # Get historical values and performance by asset
        value_history = analytics.get_portfolio_value_history(start_date, end_date)
        performance_by_asset = []
        
        for holding in self.holdings.all():
            asset_data = {
                'symbol': holding.asset.symbol,
                'name': holding.asset.name,
                'quantity': holding.quantity,
                'current_value': holding.get_current_value(),
                'cost_basis': holding.get_cost_basis(),
                'gain_loss': holding.get_current_value() - holding.get_cost_basis(),
                'allocation': asset_allocation.get(holding.asset.symbol, 0),
                'attribution': next((a for a in attribution if a['asset'] == holding.asset.symbol), None)
            }
            
            if not value_history.empty and holding.asset.symbol in value_history.columns:
                asset_data['historical_values'] = value_history[holding.asset.symbol].to_dict()
            
            performance_by_asset.append(asset_data)
        
        return {
            'start_date': start_date,
            'end_date': end_date,
            'timeframe': timeframe,
            'total_value': self.get_total_value(),
            'returns': returns,
            'risk_metrics': risk_metrics,
            'asset_allocation': asset_allocation,
            'performance_by_asset': performance_by_asset,
            'portfolio_value_history': {} if value_history.empty else value_history['total_value'].to_dict()
        }


class Asset(models.Model):
    ASSET_TYPES = [
        ('STOCK', 'Stock'),
        ('ETF', 'Exchange Traded Fund'),
        ('CRYPTO', 'Cryptocurrency'),
        ('BOND', 'Bond'),
        ('REIT', 'Real Estate Investment Trust'),
    ]
    
    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    asset_type = models.CharField(max_length=10, choices=ASSET_TYPES)
    description = models.TextField(blank=True)
    current_price = models.DecimalField(max_digits=19, decimal_places=4, null=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.symbol} - {self.name}"
    
    class Meta:
        indexes = [
            models.Index(fields=['symbol']),
            models.Index(fields=['asset_type']),
        ]


class Holding(models.Model):
    portfolio = models.ForeignKey(Portfolio, related_name='holdings', on_delete=models.CASCADE)
    asset = models.ForeignKey(Asset, related_name='holdings', on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=19, decimal_places=8, validators=[MinValueValidator(Decimal('0.00000001'))])
    
    class Meta:
        unique_together = ('portfolio', 'asset')
        indexes = [
            models.Index(fields=['portfolio', 'asset']),
        ]
    
    def get_current_value(self):
        """Calculate current value of holding"""
        return self.quantity * (self.asset.current_price or Decimal('0'))
    
    def get_cost_basis(self):
        """Calculate the total cost basis of the holding"""
        transactions = self.transactions.filter(transaction_type='BUY')
        return sum(tx.quantity * tx.price for tx in transactions)


class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('BUY', 'Buy'),
        ('SELL', 'Sell'),
        ('DIVIDEND', 'Dividend'),
        ('SPLIT', 'Stock Split'),
    ]
    
    holding = models.ForeignKey(Holding, related_name='transactions', on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    quantity = models.DecimalField(max_digits=19, decimal_places=8)
    price = models.DecimalField(max_digits=19, decimal_places=4)
    timestamp = models.DateTimeField()
    fees = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    notes = models.TextField(blank=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['holding', 'timestamp']),
            models.Index(fields=['transaction_type']),
        ]


class HistoricalPrice(models.Model):
    asset = models.ForeignKey(Asset, related_name='historical_prices', on_delete=models.CASCADE)
    date = models.DateField()
    open_price = models.DecimalField(max_digits=19, decimal_places=4)
    high_price = models.DecimalField(max_digits=19, decimal_places=4)
    low_price = models.DecimalField(max_digits=19, decimal_places=4)
    close_price = models.DecimalField(max_digits=19, decimal_places=4)
    volume = models.BigIntegerField()
    
    class Meta:
        unique_together = ('asset', 'date')
        indexes = [
            models.Index(fields=['asset', 'date']),
            models.Index(fields=['date']),
        ]
