"""
P2P serializers for API.
"""
from rest_framework import serializers
from .models import P2POffer, P2PTrade


class P2POfferSerializer(serializers.ModelSerializer):
    """Serializer for P2P offers."""
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = P2POffer
        fields = (
            'id', 'user', 'user_name', 'currency', 'price', 
            'limit_min', 'limit_max', 'available', 'payment_method', 
            'rating', 'trades_count', 'status', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'user', 'rating', 'trades_count', 'created_at', 'updated_at')


class P2PTradeSerializer(serializers.ModelSerializer):
    """Serializer for P2P trades."""
    
    class Meta:
        model = P2PTrade
        fields = (
            'id', 'offer', 'buyer', 'seller', 'currency', 'amount', 
            'price', 'total_usd', 'payment_method', 'status', 
            'payment_proof', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'buyer', 'seller', 'created_at', 'updated_at')

