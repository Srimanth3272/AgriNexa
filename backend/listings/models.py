"""
Models for crop listings and quality reports
"""
import uuid
from django.db import models
from accounts.models import User, Farmer
from django.utils import timezone


class CropListing(models.Model):
    """
    Crop listings created by farmers
    """
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('ACTIVE', 'Active'),
        ('BIDDING_CLOSED', 'Bidding Closed'),
        ('SOLD', 'Sold'),
        ('EXPIRED', 'Expired'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    QUALITY_GRADE_CHOICES = [
        ('A', 'Grade A (Premium)'),
        ('B', 'Grade B (Standard)'),
        ('C', 'Grade C (Low)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='listings')
    
    # Crop Details
    crop_type = models.CharField(max_length=100, default='PADDY')  # Fixed for MVP
    variety = models.CharField(max_length=100, help_text='e.g., Basmati 1121, Sona Masoori')
    quantity_quintals = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Availability
    available_from_date = models.DateField()
    harvest_date = models.DateField(null=True, blank=True)
    
    # Pricing
    minimum_price_per_quintal = models.DecimalField(max_digits=10, decimal_places=2)
    current_highest_bid = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Auction
    listing_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT', db_index=True)
    auction_end_date = models.DateTimeField(null=True, blank=True)
    
    # Description
    description = models.TextField(blank=True, null=True)
    farm_location = models.CharField(max_length=255, blank=True, null=True)
    
    # Photos (stored as JSON array of URLs)
    photos = models.JSONField(default=list, blank=True)
    
    # Quality
    quality_grade = models.CharField(max_length=1, choices=QUALITY_GRADE_CHOICES, null=True, blank=True, db_index=True)
    moisture_content_percent = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    broken_grain_percent = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    has_quality_report = models.BooleanField(default=False)
    
    # Statistics
    total_bids_received = models.IntegerField(default=0)
    views_count = models.IntegerField(default=0)
    
    # Winner (after auction closes) - Will be enabled when bidding app is ready
    # winner_bid = models.ForeignKey('bidding.Bid', on_delete=models.SET_NULL, null=True, blank=True, related_name='won_listing')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'crop_listings'
        verbose_name = 'Crop Listing'
        verbose_name_plural = 'Crop Listings'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['farmer']),
            models.Index(fields=['listing_status']),
            models.Index(fields=['crop_type', 'variety']),
            models.Index(fields=['quality_grade']),
            models.Index(fields=['minimum_price_per_quintal']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return f"{self.variety} - {self.quantity_quintals}q by {self.farmer.user.full_name}"
    
    def is_active(self):
        """Check if listing is currently active for bidding"""
        if self.listing_status != 'ACTIVE':
            return False
        if self.auction_end_date and timezone.now() > self.auction_end_date:
            return False
        return True
    
    def time_remaining(self):
        """Get time remaining in auction"""
        if not self.auction_end_date:
            return None
        remaining = self.auction_end_date - timezone.now()
        return remaining if remaining.total_seconds() > 0 else None


class QualityReport(models.Model):
    """
    Quality assessment reports for crop listings
    """
    REPORT_TYPE_CHOICES = [
        ('SELF_DECLARED', 'Self Declared'),
        ('LAB_TESTED', 'Lab Tested'),
        ('AI_ANALYZED', 'AI Analyzed'),
    ]
    
    QUALITY_GRADE_CHOICES = [
        ('A', 'Grade A (Premium)'),
        ('B', 'Grade B (Standard)'),
        ('C', 'Grade C (Low)'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing = models.OneToOneField(CropListing, on_delete=models.CASCADE, related_name='quality_report')
    
    # Report Details
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    quality_grade = models.CharField(max_length=1, choices=QUALITY_GRADE_CHOICES)
    
    # Quality Metrics
    moisture_content_percent = models.DecimalField(max_digits=4, decimal_places=2)
    broken_grain_percent = models.DecimalField(max_digits=4, decimal_places=2)
    foreign_matter_percent = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    discolored_grain_percent = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    grain_length_mm = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    
    # Lab Details (if lab tested)
    lab_name = models.CharField(max_length=255, blank=True, null=True)
    lab_certificate_url = models.URLField(blank=True, null=True)
    lab_certificate_number = models.CharField(max_length=100, blank=True, null=True)
    tested_date = models.DateField(null=True, blank=True)
    
    # Sample Photos
    sample_photos = models.JSONField(default=list, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'quality_reports'
        verbose_name = 'Quality Report'
        verbose_name_plural = 'Quality Reports'
    
    def __str__(self):
        return f"Quality Report for {self.listing.variety} - Grade {self.quality_grade}"
    
    def save(self, *args, **kwargs):
        """Update listing when quality report is saved"""
        super().save(*args, **kwargs)
        
        # Update listing with quality info
        self.listing.quality_grade = self.quality_grade
        self.listing.moisture_content_percent = self.moisture_content_percent
        self.listing.broken_grain_percent = self.broken_grain_percent
        self.listing.has_quality_report = True
        self.listing.save(update_fields=['quality_grade', 'moisture_content_percent', 'broken_grain_percent', 'has_quality_report'])


class MarketPrice(models.Model):
    """
    Historical market price data for price discovery
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    crop_type = models.CharField(max_length=100)
    variety = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, db_index=True)
    district = models.CharField(max_length=100, blank=True, null=True)
    mandi_name = models.CharField(max_length=255, blank=True, null=True)
    
    price_per_quintal = models.DecimalField(max_digits=10, decimal_places=2)
    price_date = models.DateField(db_index=True)
    
    source = models.CharField(max_length=100, default='AGMARKNET')
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'market_prices'
        verbose_name = 'Market Price'
        verbose_name_plural = 'Market Prices'
        ordering = ['-price_date']
        indexes = [
            models.Index(fields=['crop_type', 'variety', '-price_date']),
            models.Index(fields=['state', 'district', '-price_date']),
        ]
    
    def __str__(self):
        return f"{self.crop_type} - {self.state} - ₹{self.price_per_quintal} on {self.price_date}"
