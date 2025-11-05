"""
Market views for API.
"""
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema
from .models import Cryptocurrency, PriceHistory, ConversionRate
from .serializers import CryptocurrencySerializer, PriceHistorySerializer, ConversionRateSerializer


class CryptocurrencyViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for cryptocurrency data."""
    queryset = Cryptocurrency.objects.filter(is_active=True)
    serializer_class = CryptocurrencySerializer
    permission_classes = [AllowAny]
    search_fields = ['symbol', 'name']
    filterset_fields = ['symbol', 'is_active']
    
    @extend_schema(
        summary="List cryptocurrencies",
        description="Get all active cryptocurrencies with prices",
        tags=["Market"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get cryptocurrency details",
        description="Get details of a specific cryptocurrency",
        tags=["Market"]
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get price history",
        description="Get price history for a cryptocurrency",
        tags=["Market"]
    )
    @action(detail=True, methods=['get'])
    def price_history(self, request, pk=None):
        """Get price history for a cryptocurrency."""
        crypto = self.get_object()
        history = PriceHistory.objects.filter(cryptocurrency=crypto)[:100]
        serializer = PriceHistorySerializer(history, many=True)
        return Response(serializer.data)


class ConversionRateViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for conversion rates."""
    queryset = ConversionRate.objects.filter(is_active=True)
    serializer_class = ConversionRateSerializer
    permission_classes = [AllowAny]
    filterset_fields = ['from_currency', 'to_currency', 'is_active']
    search_fields = ['from_currency', 'to_currency']
    ordering_fields = ['last_updated']

