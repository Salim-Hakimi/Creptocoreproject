"""
URL routing for market app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CryptocurrencyViewSet, ConversionRateViewSet

router = DefaultRouter()
router.register(r'cryptocurrencies', CryptocurrencyViewSet, basename='cryptocurrency')
router.register(r'conversion-rates', ConversionRateViewSet, basename='conversion-rate')

urlpatterns = [
    path('', include(router.urls)),
]

