"""
P2P views for API.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema
from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import P2POffer, P2PTrade
from .serializers import P2POfferSerializer, P2PTradeSerializer


class P2POfferViewSet(viewsets.ModelViewSet):
    """ViewSet for P2P offers."""
    queryset = P2POffer.objects.filter(status='active')
    serializer_class = P2POfferSerializer
    permission_classes = [AllowAny]  # Allow viewing, but require auth for creating
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['currency', 'payment_method', 'status']
    search_fields = ['currency', 'payment_method']
    ordering_fields = ['price', 'rating', 'created_at']
    ordering = ['-created_at']
    
    def get_permissions(self):
        """Override to require auth for create/update/delete."""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated()]
        return [AllowAny()]
    
    def perform_create(self, serializer):
        """Set user when creating offer."""
        serializer.save(user=self.request.user)
    
    @extend_schema(
        summary="List P2P offers",
        description="Get all active P2P offers",
        tags=["P2P"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Create P2P offer",
        description="Create a new P2P offer",
        tags=["P2P"]
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @extend_schema(
        summary="Start P2P trade",
        description="Start a trade with a P2P offer",
        tags=["P2P"]
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def buy(self, request, pk=None):
        """Start a P2P trade."""
        offer = self.get_object()
        
        if offer.user == request.user:
            return Response(
                {'error': 'Cannot buy from your own offer'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if offer.status != 'active':
            return Response(
                {'error': 'Offer is not active'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create trade (simplified)
        trade = P2PTrade.objects.create(
            offer=offer,
            buyer=request.user,
            seller=offer.user,
            currency=offer.currency,
            amount=offer.available,  # Simplified - would come from request
            price=offer.price,
            total_usd=offer.available * offer.price,
            payment_method=offer.payment_method,
            status='pending'
        )
        
        return Response(
            P2PTradeSerializer(trade).data, 
            status=status.HTTP_201_CREATED
        )


class P2PTradeViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for P2P trades."""
    serializer_class = P2PTradeSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return trades where user is buyer or seller."""
        return P2PTrade.objects.filter(
            Q(buyer=self.request.user) | Q(seller=self.request.user)
        )
    
    @extend_schema(
        summary="List P2P trades",
        description="Get user's P2P trades",
        tags=["P2P"]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
