"""
Wallet serializers for API.
"""
from rest_framework import serializers
from .models import Wallet, Transaction


class WalletSerializer(serializers.ModelSerializer):
    """Serializer for wallet details."""
    
    class Meta:
        model = Wallet
        fields = ('id', 'asset', 'balance', 'available', 'locked', 'updated_at')
        read_only_fields = ('id', 'updated_at')


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for transaction details."""
    
    class Meta:
        model = Transaction
        fields = (
            'id', 'transaction_type', 'asset', 'amount', 
            'usd_value', 'status', 'transaction_id', 'metadata', 
            'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'transaction_id', 'created_at', 'updated_at')

