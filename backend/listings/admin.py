"""
Admin configuration for listings app
"""
from django.contrib import admin
from .models import CropListing, QualityReport, MarketPrice


@admin.register(CropListing)
class CropListingAdmin(admin.ModelAdmin):
    list_display = ('variety', 'farmer', 'quantity_quintals', 'minimum_price_per_quintal', 
                    'quality_grade', 'listing_status', 'auction_end_date', 'total_bids_received', 'created_at')
    list_filter = ('listing_status', 'quality_grade', 'crop_type', 'created_at')
    search_fields = ('variety', 'farmer__user__full_name', 'farm_location', 'description')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'total_bids_received', 'views_count', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Farmer', {
            'fields': ('farmer',)
        }),
        ('Crop Details', {
            'fields': ('crop_type', 'variety', 'quantity_quintals', 'available_from_date', 'harvest_date')
        }),
        ('Pricing', {
            'fields': ('minimum_price_per_quintal', 'current_highest_bid')
        }),
        ('Auction', {
            'fields': ('listing_status', 'auction_end_date', 'winner_bid')
        }),
        ('Quality', {
            'fields': ('quality_grade', 'moisture_content_percent', 'broken_grain_percent', 'has_quality_report')
        }),
        ('Details', {
            'fields': ('description', 'farm_location', 'photos')
        }),
        ('Statistics', {
            'fields': ('total_bids_received', 'views_count', 'created_at', 'updated_at')
        }),
    )


@admin.register(QualityReport)
class QualityReportAdmin(admin.ModelAdmin):
    list_display = ('listing', 'quality_grade', 'report_type', 'moisture_content_percent', 
                    'broken_grain_percent', 'lab_name', 'tested_date', 'created_at')
    list_filter = ('quality_grade', 'report_type', 'created_at')
    search_fields = ('listing__variety', 'lab_name', 'lab_certificate_number')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at', 'updated_at')


@admin.register(MarketPrice)
class MarketPriceAdmin(admin.ModelAdmin):
    list_display = ('crop_type', 'variety', 'state', 'district', 'price_per_quintal', 
                    'price_date', 'source', 'created_at')
    list_filter = ('crop_type', 'state', 'source', 'price_date')
    search_fields = ('crop_type', 'variety', 'state', 'district', 'mandi_name')
    ordering = ('-price_date', 'state')
    readonly_fields = ('id', 'created_at')
