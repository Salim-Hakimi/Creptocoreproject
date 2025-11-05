"""
Market serializers for API.
"""
from rest_framework import serializers
from .models import Cryptocurrency, PriceHistory, ConversionRate


class CryptocurrencySerializer(serializers.ModelSerializer):
    """Serializer for cryptocurrency data."""
    
    class Meta:
        model = Cryptocurrency
        fields = (
            'id', 'symbol', 'name', 'price', 'change_24h', 
            'volume_24h', 'market_cap', 'color', 'is_active', 
            'updated_at'
        )
        read_only_fields = ('id', 'updated_at')


class PriceHistorySerializer(serializers.ModelSerializer):
    """Serializer for price history."""
    
    class Meta:
        model = PriceHistory
        fields = ('id', 'price', 'volume', 'timestamp')
        read_only_fields = ('id', 'timestamp')


class ConversionRateSerializer(serializers.ModelSerializer):
    """Serializer for conversion rates."""

    class Meta:
        model = ConversionRate
        fields = (
            'id', 'from_currency', 'to_currency', 'rate', 'inverse_rate',
            'is_active', 'last_updated'
        )
        read_only_fields = ('id', 'last_updated')

