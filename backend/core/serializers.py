from rest_framework import serializers
from .models import Portfolio, Asset, Holding, Transaction, HistoricalPrice


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = '__all__'


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'


class HoldingSerializer(serializers.ModelSerializer):
    asset = AssetSerializer(read_only=True)
    asset_id = serializers.PrimaryKeyRelatedField(
        queryset=Asset.objects.all(),
        source='asset',
        write_only=True
    )
    current_value = serializers.DecimalField(
        max_digits=19,
        decimal_places=4,
        read_only=True,
        source='get_current_value'
    )
    cost_basis = serializers.DecimalField(
        max_digits=19,
        decimal_places=4,
        read_only=True,
        source='get_cost_basis'
    )
    
    class Meta:
        model = Holding
        fields = ['id', 'portfolio', 'asset', 'asset_id', 'quantity',
                 'current_value', 'cost_basis']
        read_only_fields = ['portfolio']


class PortfolioSerializer(serializers.ModelSerializer):
    holdings = HoldingSerializer(many=True, read_only=True)
    total_value = serializers.DecimalField(
        max_digits=19,
        decimal_places=4,
        read_only=True,
        source='get_total_value'
    )
    
    class Meta:
        model = Portfolio
        fields = ['id', 'name', 'description', 'created_at', 'updated_at',
                 'holdings', 'total_value']
        read_only_fields = ['owner']
    
    def create(self, validated_data):
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)


class HistoricalPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistoricalPrice
        fields = '__all__'