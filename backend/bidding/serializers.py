"""
DRF Serializers for bidding
"""
from rest_framework import serializers
from .models import Bid, BidHistory
from listings.serializers import CropListingSerializer
from accounts.serializers import BuyerProfileSerializer


class BidSerializer(serializers.ModelSerializer):
    """
    Serializer for bids (list view)
    """
    buyer_name = serializers.CharField(source='buyer.user.full_name', read_only=True)
    buyer_business = serializers.CharField(source='buyer.business_name', read_only=True)
    listing_variety = serializers.CharField(source='listing.variety', read_only=True)
    listing_quantity = serializers.DecimalField(source='listing.quantity_quintals', max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = Bid
        fields = ('id', 'listing', 'listing_variety', 'listing_quantity', 'buyer', 
                  'buyer_name', 'buyer_business', 'bid_amount_per_quintal', 'total_bid_amount',
                  'bid_status', 'is_winning', 'buyer_notes', 'created_at')
        read_only_fields = ('id', 'buyer', 'total_bid_amount', 'bid_status', 'is_winning', 'created_at')


class BidDetailSerializer(serializers.ModelSerializer):
    """
    Detailed serializer for bids (detail view)
    """
    buyer_profile = BuyerProfileSerializer(source='buyer', read_only=True)
    listing_details = CropListingSerializer(source='listing', read_only=True)
    
    class Meta:
        model = Bid
        fields = '__all__'
        read_only_fields = ('id', 'total_bid_amount', 'bid_status', 'is_winning', 'created_at', 'updated_at')


class PlaceBidSerializer(serializers.Serializer):
    """
    Serializer for placing a new bid
    """
    listing_id = serializers.UUIDField()
    bid_amount_per_quintal = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=0)
    buyer_notes = serializers.CharField(required=False, allow_blank=True, max_length=500)
    
    def validate_bid_amount_per_quintal(self, value):
        """Validate bid amount"""
        if value <= 0:
            raise serializers.ValidationError("Bid amount must be greater than 0")
        return value
    
    def validate_listing_id(self, value):
        """Validate listing exists and is active"""
        from listings.models import CropListing
        
        try:
            listing = CropListing.objects.get(id=value)
        except CropListing.DoesNotExist:
            raise serializers.ValidationError("Listing not found")
        
        if not listing.is_active():
            raise serializers.ValidationError("This listing is not active for bidding")
        
        return value
    
    def validate(self, attrs):
        """Cross-field validation"""
        from listings.models import CropListing
        
        listing = CropListing.objects.get(id=attrs['listing_id'])
        bid_amount = attrs['bid_amount_per_quintal']
        
        # Check minimum price
        if bid_amount < listing.minimum_price_per_quintal:
            raise serializers.ValidationError({
                'bid_amount_per_quintal': f"Bid must be at least ₹{listing.minimum_price_per_quintal}/quintal"
            })
        
        # Check if higher than current highest bid
        if listing.current_highest_bid and bid_amount <= listing.current_highest_bid:
            raise serializers.ValidationError({
                'bid_amount_per_quintal': f"Bid must be higher than current highest bid of ₹{listing.current_highest_bid}/quintal"
            })
        
        return attrs


class BidHistorySerializer(serializers.ModelSerializer):
    """
    Serializer for bid history
    """
    class Meta:
        model = BidHistory
        fields = '__all__'
        read_only_fields = ('id', 'created_at')
