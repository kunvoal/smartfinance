from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Portfolio, Asset, Holding, Transaction, HistoricalPrice
from .serializers import (
    PortfolioSerializer,
    AssetSerializer,
    HoldingSerializer,
    TransactionSerializer,
    HistoricalPriceSerializer
)


class PortfolioViewSet(viewsets.ModelViewSet):
    serializer_class = PortfolioSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['name', 'description']
    filterset_fields = ['created_at']
    
    def get_queryset(self):
        return Portfolio.objects.filter(owner=self.request.user)
    
    @action(detail=True, methods=['get'])
    def performance(self, request, pk=None):
        portfolio = self.get_object()
        timeframe = request.query_params.get('timeframe', '1Y')
        performance_data = portfolio.get_performance(timeframe=timeframe)
        return Response(performance_data)


class AssetViewSet(viewsets.ModelViewSet):
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['symbol', 'name', 'description']
    filterset_fields = ['asset_type']


class HoldingViewSet(viewsets.ModelViewSet):
    serializer_class = HoldingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['portfolio', 'asset']
    
    def get_queryset(self):
        return Holding.objects.filter(portfolio__owner=self.request.user)
    
    def perform_create(self, serializer):
        portfolio_id = self.request.data.get('portfolio')
        portfolio = Portfolio.objects.get(id=portfolio_id, owner=self.request.user)
        serializer.save(portfolio=portfolio)


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['holding', 'transaction_type', 'timestamp']
    
    def get_queryset(self):
        return Transaction.objects.filter(holding__portfolio__owner=self.request.user)


class HistoricalPriceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = HistoricalPrice.objects.all()
    serializer_class = HistoricalPriceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['asset', 'date']
