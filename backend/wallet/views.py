"""
Wallet views for API.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema
from django.db.models import Sum
from .models import Wallet, Transaction
from .serializers import WalletSerializer, TransactionSerializer


class WalletViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for wallet operations."""
    serializer_class = WalletSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Wallet.objects.filter(user=self.request.user)
    
    @extend_schema(
        summary="List user wallets",
        description="Get all wallets for the current user",
        tags=["Wallet"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get wallet details",
        description="Get details of a specific wallet",
        tags=["Wallet"]
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get total balance",
        description="Get total USD value of all wallets",
        tags=["Wallet"]
    )
    @action(detail=False, methods=['get'])
    def total_balance(self, request):
        """Calculate total USD value of all wallets."""
        # This would require current market prices - simplified for now
        wallets = self.get_queryset()
        total = sum(wallet.balance for wallet in wallets)  # Simplified
        return Response({'total_balance_usd': float(total)})


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for transaction history."""
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)
    
    @extend_schema(
        summary="List transactions",
        description="Get transaction history for the current user",
        tags=["Wallet"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get transaction details",
        description="Get details of a specific transaction",
        tags=["Wallet"]
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

