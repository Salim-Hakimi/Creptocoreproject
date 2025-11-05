"""
Wallet models for Crypto Core.
"""
from django.db import models
from django.conf import settings
from decimal import Decimal


class Wallet(models.Model):
    """
    User wallet for storing cryptocurrency balances.
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wallets')
    asset = models.CharField(max_length=10)  # BTC, ETH, USDT, etc.
    balance = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0.0'))
    available = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0.0'))
    locked = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0.0'))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'wallets'
        unique_together = ('user', 'asset')
        indexes = [
            models.Index(fields=['user', 'asset']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.asset}: {self.balance}"


class Transaction(models.Model):
    """
    Transaction history for wallet operations.
    """
    TRANSACTION_TYPES = [
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('buy', 'Buy'),
        ('sell', 'Sell'),
        ('transfer', 'Transfer'),
        ('p2p', 'P2P Trade'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    asset = models.CharField(max_length=10)
    amount = models.DecimalField(max_digits=20, decimal_places=8)
    usd_value = models.DecimalField(max_digits=20, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    transaction_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'transactions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['asset', 'status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.transaction_type} {self.amount} {self.asset}"

