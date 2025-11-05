"""
Admin configuration for converter app.
"""
from django.contrib import admin
from .models import Quote


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ('user', 'from_currency', 'to_currency', 'from_amount', 'to_amount', 'expires_at', 'is_executed', 'created_at')
    list_filter = ('is_executed', 'created_at', 'expires_at')
    search_fields = ('user__email', 'from_currency', 'to_currency')
    readonly_fields = ('created_at',)

