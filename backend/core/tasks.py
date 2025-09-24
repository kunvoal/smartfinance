from celery import shared_task
from datetime import datetime, timedelta
import yfinance as yf
from .models import Asset, HistoricalPrice


@shared_task
def update_asset_prices():
    """Update current prices for all assets"""
    assets = Asset.objects.all()
    for asset in assets:
        if asset.asset_type in ['STOCK', 'ETF']:
            try:
                ticker = yf.Ticker(asset.symbol)
                current_price = ticker.info.get('regularMarketPrice')
                if current_price:
                    asset.current_price = current_price
                    asset.save()
            except Exception as e:
                print(f"Error updating price for {asset.symbol}: {str(e)}")


@shared_task
def fetch_historical_prices(symbol, days=30):
    """Fetch historical price data for an asset"""
    try:
        asset = Asset.objects.get(symbol=symbol)
        ticker = yf.Ticker(symbol)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Fetch historical data
        hist = ticker.history(start=start_date, end=end_date)
        
        # Save historical prices
        for date, row in hist.iterrows():
            HistoricalPrice.objects.update_or_create(
                asset=asset,
                date=date.date(),
                defaults={
                    'open_price': row['Open'],
                    'high_price': row['High'],
                    'low_price': row['Low'],
                    'close_price': row['Close'],
                    'volume': row['Volume']
                }
            )
    except Exception as e:
        print(f"Error fetching historical data for {symbol}: {str(e)}")


@shared_task
def calculate_portfolio_metrics():
    """Calculate and update portfolio metrics"""
    from .models import Portfolio
    
    portfolios = Portfolio.objects.all()
    for portfolio in portfolios:
        try:
            # Update total value
            total_value = portfolio.get_total_value()
            
            # Calculate other metrics
            # TODO: Implement additional portfolio metrics
            
        except Exception as e:
            print(f"Error calculating metrics for portfolio {portfolio.id}: {str(e)}")