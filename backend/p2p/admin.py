"""
Admin configuration for p2p app.
"""
from django.contrib import admin
from .models import P2POffer, P2PTrade


@admin.register(P2POffer)
class P2POfferAdmin(admin.ModelAdmin):
    list_display = ('user', 'currency', 'price', 'available', 'payment_method', 'rating', 'status', 'created_at')
    list_filter = ('currency', 'payment_method', 'status', 'created_at')
    search_fields = ('user__email', 'currency')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(P2PTrade)
class P2PTradeAdmin(admin.ModelAdmin):
    list_display = ('buyer', 'seller', 'currency', 'amount', 'price', 'total_usd', 'status', 'created_at')
    list_filter = ('status', 'currency', 'created_at')
    search_fields = ('buyer__email', 'seller__email', 'currency')
    readonly_fields = ('created_at', 'updated_at')

