"""
URL routing for p2p app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import P2POfferViewSet, P2PTradeViewSet

router = DefaultRouter()
router.register(r'offers', P2POfferViewSet, basename='p2p-offer')
router.register(r'trades', P2PTradeViewSet, basename='p2p-trade')

urlpatterns = [
    path('', include(router.urls)),
]

