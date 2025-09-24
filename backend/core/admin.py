from django.contrib import admin
from .models import Portfolio, Asset, Holding, Transaction, HistoricalPrice


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'created_at', 'updated_at')
    list_filter = ('owner', 'created_at')
    search_fields = ('name', 'description', 'owner__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('symbol', 'name', 'asset_type', 'current_price', 'last_updated')
    list_filter = ('asset_type', 'last_updated')
    search_fields = ('symbol', 'name', 'description')
    readonly_fields = ('last_updated',)


@admin.register(Holding)
class HoldingAdmin(admin.ModelAdmin):
    list_display = ('portfolio', 'asset', 'quantity')
    list_filter = ('portfolio__owner', 'asset__asset_type')
    search_fields = ('portfolio__name', 'asset__symbol', 'asset__name')
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('portfolio', 'asset')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('holding', 'transaction_type', 'quantity', 'price', 'timestamp')
    list_filter = ('transaction_type', 'timestamp', 'holding__portfolio__owner')
    search_fields = ('holding__asset__symbol', 'notes')
    readonly_fields = ('timestamp',)
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('holding__portfolio', 'holding__asset')


@admin.register(HistoricalPrice)
class HistoricalPriceAdmin(admin.ModelAdmin):
    list_display = ('asset', 'date', 'open_price', 'close_price', 'volume')
    list_filter = ('asset__asset_type', 'date')
    search_fields = ('asset__symbol', 'asset__name')
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('asset')
