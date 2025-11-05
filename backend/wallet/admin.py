"""
Admin configuration for wallet app.
"""
from django.contrib import admin
from .models import Wallet, Transaction


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'asset', 'balance', 'available', 'locked', 'updated_at')
    list_filter = ('asset', 'updated_at')
    search_fields = ('user__email', 'asset')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'asset', 'amount', 'usd_value', 'status', 'created_at')
    list_filter = ('transaction_type', 'status', 'asset', 'created_at')
    search_fields = ('user__email', 'transaction_id', 'asset')
    readonly_fields = ('created_at', 'updated_at')

