"""
Admin configuration for accounts app
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Farmer, Buyer, OTPVerification


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('phone_number', 'full_name', 'user_type', 'is_verified', 'is_active', 'created_at')
    list_filter = ('user_type', 'is_verified', 'is_active', 'created_at')
    search_fields = ('phone_number', 'full_name', 'email')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {'fields': ('phone_number', 'password')}),
        ('Personal Info', {'fields': ('full_name', 'email', 'profile_photo_url')}),
        ('User Type', {'fields': ('user_type',)}),
        ('Verification', {'fields': ('is_verified', 'aadhaar_number', 'pan_number', 'verification_documents')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('phone_number', 'full_name', 'user_type', 'password1', 'password2'),
        }),
    )


@admin.register(Farmer)
class FarmerAdmin(admin.ModelAdmin):
    list_display = ('user', 'farm_name', 'state', 'district', 'rating', 'total_listings', 'successful_transactions')
    list_filter = ('state', 'district', 'created_at')
    search_fields = ('user__phone_number', 'user__full_name', 'farm_name', 'district')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Farm Details', {'fields': ('farm_name', 'farm_address', 'state', 'district', 'pin_code', 'farm_size_acres')}),
        ('Location', {'fields': ('latitude', 'longitude')}),
        ('Documents', {'fields': ('land_ownership_doc_url',)}),
        ('Bank Details', {'fields': ('bank_account_number', 'bank_ifsc_code', 'bank_account_name')}),
        ('Statistics', {'fields': ('total_listings', 'successful_transactions', 'rating')}),
    )
    
    readonly_fields = ('total_listings', 'successful_transactions')


@admin.register(Buyer)
class BuyerAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'user', 'business_type', 'state', 'district', 'rating', 'total_purchases')
    list_filter = ('business_type', 'state', 'district', 'created_at')
    search_fields = ('user__phone_number', 'user__full_name', 'business_name', 'gst_number')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Business Details', {'fields': ('business_name', 'business_type', 'gst_number', 'fssai_license', 'processing_capacity_tons_day')}),
        ('Address', {'fields': ('business_address', 'state', 'district', 'pin_code')}),
        ('Bank Details', {'fields': ('bank_account_number', 'bank_ifsc_code', 'bank_account_name')}),
        ('Statistics', {'fields': ('total_purchases', 'total_bids_placed', 'rating')}),
    )
    
    readonly_fields = ('total_purchases', 'total_bids_placed')


@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
    list_display = ('phone_number', 'otp_code', 'is_verified', 'expires_at', 'created_at')
    list_filter = ('is_verified', 'created_at')
    search_fields = ('phone_number',)
    ordering = ('-created_at',)
    readonly_fields = ('created_at',)
