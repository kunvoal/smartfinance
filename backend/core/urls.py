from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PortfolioViewSet,
    AssetViewSet,
    HoldingViewSet,
    TransactionViewSet,
    HistoricalPriceViewSet
)

router = DefaultRouter()
router.register(r'portfolios', PortfolioViewSet, basename='portfolio')
router.register(r'assets', AssetViewSet, basename='asset')
router.register(r'holdings', HoldingViewSet, basename='holding')
router.register(r'transactions', TransactionViewSet, basename='transaction')
router.register(r'historical-prices', HistoricalPriceViewSet, basename='historical-price')

urlpatterns = [
    path('', include(router.urls)),
]