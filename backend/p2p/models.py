"""
P2P models for peer-to-peer trading.
"""
from django.db import models
from django.conf import settings
from decimal import Decimal


class P2POffer(models.Model):
    """
    P2P trading offer.
    """
    PAYMENT_METHODS = [
        ('azizi', 'Azizi Bank'),
        ('islami', 'Islami Bank'),
        ('pashtani', 'Pashtani Bank'),
        ('bank_e_millie', 'Bank-e-Millie'),
        ('bank_transfer', 'Bank Transfer'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='p2p_offers')
    currency = models.CharField(max_length=10)  # BTC, ETH, USDT
    price = models.DecimalField(max_digits=20, decimal_places=2)
    limit_min = models.DecimalField(max_digits=20, decimal_places=2)
    limit_max = models.DecimalField(max_digits=20, decimal_places=2)
    available = models.DecimalField(max_digits=20, decimal_places=8)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal('5.0'))
    trades_count = models.IntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'p2p_offers'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['currency', 'status']),
            models.Index(fields=['user', 'status']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.currency} @ ${self.price}"


class P2PTrade(models.Model):
    """
    P2P trade transaction.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('released', 'Released'),
        ('completed', 'Completed'),
        ('disputed', 'Disputed'),
        ('cancelled', 'Cancelled'),
    ]
    
    offer = models.ForeignKey(P2POffer, on_delete=models.CASCADE, related_name='trades')
    buyer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='p2p_trades_bought')
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='p2p_trades_sold')
    currency = models.CharField(max_length=10)
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    price = models.DecimalField(max_digits=20, decimal_places=2)
    total_usd = models.DecimalField(max_digits=20, decimal_places=2)
    payment_method = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_proof = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'p2p_trades'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['buyer', 'status']),
            models.Index(fields=['seller', 'status']),
        ]

