"""
Converter views for API.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from drf_spectacular.utils import extend_schema
from datetime import datetime, timedelta
from decimal import Decimal
from django.utils import timezone
from market.models import Cryptocurrency
from .models import Quote
from .serializers import QuoteSerializer, CreateQuoteSerializer, ExecuteQuoteSerializer


@extend_schema(
    summary="Create conversion quote",
    description="Get a quote for converting between cryptocurrencies",
    tags=["Converter"]
)
@api_view(['POST'])
@permission_classes([AllowAny])
def create_quote(request):
    """Create a conversion quote."""
    serializer = CreateQuoteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    from_currency = serializer.validated_data['from_currency']
    to_currency = serializer.validated_data['to_currency']
    from_amount = Decimal(str(serializer.validated_data['from_amount']))
    
    # Get current prices
    try:
        from_crypto = Cryptocurrency.objects.get(symbol=from_currency)
        to_crypto = Cryptocurrency.objects.get(symbol=to_currency)
    except Cryptocurrency.DoesNotExist:
        return Response(
            {'error': 'Cryptocurrency not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Calculate conversion
    exchange_rate = from_crypto.price / to_crypto.price
    fee = from_amount * Decimal('0.0025')  # 0.25% fee
    slippage = from_amount * Decimal('0.0005')  # 0.05% slippage
    to_amount = (from_amount - fee - slippage) * exchange_rate
    
    # Create quote
    quote = Quote.objects.create(
        user=request.user if request.user.is_authenticated else None,
        from_currency=from_currency,
        to_currency=to_currency,
        from_amount=from_amount,
        to_amount=to_amount,
        exchange_rate=exchange_rate,
        fee=fee,
        slippage=slippage,
        expires_at=timezone.now() + timedelta(minutes=3)
    )
    
    return Response(QuoteSerializer(quote).data, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Execute conversion",
    description="Execute a conversion quote",
    tags=["Converter"]
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def execute_conversion(request):
    """Execute a conversion quote."""
    serializer = ExecuteQuoteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    quote_id = serializer.validated_data['quote_id']
    
    try:
        quote = Quote.objects.get(id=quote_id, user=request.user, is_executed=False)
    except Quote.DoesNotExist:
        return Response(
            {'error': 'Quote not found or already executed'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Check if quote expired
    if quote.expires_at < timezone.now():
        return Response(
            {'error': 'Quote has expired'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Execute conversion (simplified - would update wallets in real implementation)
    quote.is_executed = True
    quote.save()
    
    return Response({
        'message': 'Conversion executed successfully',
        'quote': QuoteSerializer(quote).data
    }, status=status.HTTP_200_OK)

