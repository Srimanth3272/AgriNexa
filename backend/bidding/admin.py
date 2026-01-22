"""
Admin configuration for bidding app
"""
from django.contrib import admin
from .models import Bid, BidHistory


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ('listing', 'buyer', 'bid_amount_per_quintal', 'total_bid_amount', 
                    'bid_status', 'is_winning', 'created_at')
    list_filter = ('bid_status', 'is_winning', 'created_at')
    search_fields = ('listing__variety', 'buyer__user__full_name', 'buyer__business_name')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'total_bid_amount', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Bid Information', {
            'fields': ('listing', 'buyer', 'bid_amount_per_quintal', 'total_bid_amount')
        }),
        ('Status', {
            'fields': ('bid_status', 'is_winning')
        }),
        ('Additional Info', {
            'fields': ('buyer_notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(BidHistory)
class BidHistoryAdmin(admin.ModelAdmin):
    list_display = ('bid', 'action', 'bid_amount', 'previous_status', 'new_status', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('bid__listing__variety', 'bid__buyer__user__full_name')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at')
