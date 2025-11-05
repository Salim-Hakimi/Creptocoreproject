"""
Market models for cryptocurrency prices.
"""
from django.db import models
from decimal import Decimal


class Cryptocurrency(models.Model):
    """
    Cryptocurrency information.
    """
    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0.0'))
    change_24h = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.0'))
    volume_24h = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.0'))
    market_cap = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.0'))
    color = models.CharField(max_length=7, default='#000000')  # Hex color
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'cryptocurrencies'
        ordering = ['market_cap']
    
    def __str__(self):
        return f"{self.name} ({self.symbol})"


class PriceHistory(models.Model):
    """
    Historical price data for cryptocurrencies.
    """
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='price_history')
    price = models.DecimalField(max_digits=20, decimal_places=8)
    volume = models.DecimalField(max_digits=20, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'price_history'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['cryptocurrency', '-timestamp']),
        ]


class ConversionRate(models.Model):
    """
    Fiat/crypto conversion rates (e.g., USDT/AFN).
    """
    from_currency = models.CharField(max_length=10)
    to_currency = models.CharField(max_length=10)
    rate = models.DecimalField(max_digits=20, decimal_places=8)
    inverse_rate = models.DecimalField(max_digits=20, decimal_places=8)
    is_active = models.BooleanField(default=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversion_rates'
        unique_together = ('from_currency', 'to_currency')
        indexes = [
            models.Index(fields=['from_currency', 'to_currency']),
        ]

    def __str__(self):
        return f"{self.from_currency}->{self.to_currency}: {self.rate}"

