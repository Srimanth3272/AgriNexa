"""
DRF Serializers for crop listings
"""
from rest_framework import serializers
from .models import CropListing, QualityReport, MarketPrice
from accounts.serializers import FarmerProfileSerializer


class QualityReportSerializer(serializers.ModelSerializer):
    """
    Serializer for quality reports
    """
    class Meta:
        model = QualityReport
        fields = '__all__'
        read_only_fields = ('id', 'listing', 'created_at', 'updated_at')


class CropListingSerializer(serializers.ModelSerializer):
    """
    Serializer for crop listings (list view)
    """
    farmer_name = serializers.CharField(source='farmer.user.full_name', read_only=True)
    farmer_rating = serializers.DecimalField(source='farmer.rating', max_digits=3, decimal_places=2, read_only=True)
    time_remaining_hours = serializers.SerializerMethodField()
    is_active = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = CropListing
        fields = ('id', 'farmer', 'farmer_name', 'farmer_rating', 'crop_type', 'variety', 
                  'quantity_quintals', 'minimum_price_per_quintal', 'current_highest_bid',
                  'quality_grade', 'moisture_content_percent', 'broken_grain_percent',
                  'listing_status', 'auction_end_date', 'time_remaining_hours', 'is_active',
                  'farm_location', 'photos', 'total_bids_received', 'views_count',
                  'has_quality_report', 'created_at')
        read_only_fields = ('id', 'farmer', 'current_highest_bid', 'total_bids_received', 
                           'views_count', 'has_quality_report', 'created_at')
    
    def get_time_remaining_hours(self, obj):
        """Calculate hours remaining in auction"""
        time_remaining = obj.time_remaining()
        if time_remaining:
            return round(time_remaining.total_seconds() / 3600, 1)
        return None


class CropListingDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for crop listings (detail view)
    """
    farmer_profile = FarmerProfileSerializer(source='farmer', read_only=True)
    quality_report = QualityReportSerializer(read_only=True)
    time_remaining_hours = serializers.SerializerMethodField()
    is_active = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = CropListing
        fields = '__all__'
        read_only_fields = ('id', 'current_highest_bid', 'total_bids_received', 
                           'views_count', 'winner_bid', 'created_at', 'updated_at')
    
    def get_time_remaining_hours(self, obj):
        """Calculate hours remaining in auction"""
        time_remaining = obj.time_remaining()
        if time_remaining:
            return round(time_remaining.total_seconds() / 3600, 1)
        return None


class CropListingCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating crop listings
    """
    auction_duration_hours = serializers.IntegerField(write_only=True, min_value=24, max_value=168)  # 1-7 days
    
    class Meta:
        model = CropListing
        fields = ('crop_type', 'variety', 'quantity_quintals', 'available_from_date', 
                  'harvest_date', 'minimum_price_per_quintal', 'auction_duration_hours',
                  'description', 'farm_location', 'photos', 'moisture_content_percent', 
                  'broken_grain_percent')
    
    def validate(self, attrs):
        """Validate listing data"""
        if attrs['quantity_quintals'] <= 0:
            raise serializers.ValidationError({"quantity_quintals": "Quantity must be greater than 0"})
        
        if attrs['minimum_price_per_quintal'] <= 0:
            raise serializers.ValidationError({"minimum_price_per_quintal": "Price must be greater than 0"})
        
        return attrs
    
    def create(self, validated_data):
        """Create listing with auction end date"""
        from django.utils import timezone
        from datetime import timedelta
        
        auction_duration = validated_data.pop('auction_duration_hours')
        
        # Calculate auction end date
        auction_end_date = timezone.now() + timedelta(hours=auction_duration)
        
        # Get farmer from request user
        farmer = self.context['request'].user.farmer_profile
        
        listing = CropListing.objects.create(
            farmer=farmer,
            auction_end_date=auction_end_date,
            listing_status='ACTIVE',  # Automatically activate
            **validated_data
        )
        
        return listing


class MarketPriceSerializer(serializers.ModelSerializer):
    """
    Serializer for market prices
    """
    class Meta:
        model = MarketPrice
        fields = '__all__'
        read_only_fields = ('id', 'created_at')


class PriceSuggestionSerializer(serializers.Serializer):
    """
    Serializer for price suggestions
    """
    crop_type = serializers.CharField(default='PADDY')
    variety = serializers.CharField(required=False, allow_blank=True)
    state = serializers.CharField(required=False, allow_blank=True)
