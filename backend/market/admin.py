"""
Admin configuration for market app.
"""
from django.contrib import admin
from .models import Cryptocurrency, PriceHistory


@admin.register(Cryptocurrency)
class CryptocurrencyAdmin(admin.ModelAdmin):
    list_display = ('symbol', 'name', 'price', 'change_24h', 'market_cap', 'is_active', 'updated_at')
    list_filter = ('is_active', 'updated_at')
    search_fields = ('symbol', 'name')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ('cryptocurrency', 'price', 'volume', 'timestamp')
    list_filter = ('timestamp',)
    readonly_fields = ('timestamp',)

