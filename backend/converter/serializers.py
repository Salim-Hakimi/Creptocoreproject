"""
Converter serializers for API.
"""
from rest_framework import serializers
from .models import Quote


class QuoteSerializer(serializers.ModelSerializer):
    """Serializer for conversion quotes."""
    
    class Meta:
        model = Quote
        fields = (
            'id', 'from_currency', 'to_currency', 'from_amount', 
            'to_amount', 'exchange_rate', 'fee', 'slippage', 
            'expires_at', 'is_executed', 'created_at'
        )
        read_only_fields = ('id', 'to_amount', 'exchange_rate', 'fee', 'slippage', 'expires_at', 'is_executed', 'created_at')


class CreateQuoteSerializer(serializers.Serializer):
    """Serializer for creating a quote."""
    from_currency = serializers.CharField(max_length=10)
    to_currency = serializers.CharField(max_length=10)
    from_amount = serializers.DecimalField(max_digits=20, decimal_places=8)


class ExecuteQuoteSerializer(serializers.Serializer):
    """Serializer for executing a quote."""
    quote_id = serializers.IntegerField()

