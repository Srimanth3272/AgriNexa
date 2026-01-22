"""
Models for bidding system
"""
import uuid
from django.db import models
from accounts.models import User, Buyer
from listings.models import CropListing
from django.core.exceptions import ValidationError
from django.utils import timezone


class Bid(models.Model):
    """
    Bids placed by buyers on crop listings
    """
    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('OUTBID', 'Outbid'),
        ('WINNING', 'Winning'),
        ('WON', 'Won'),
        ('LOST', 'Lost'),
        ('WITHDRAWN', 'Withdrawn'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relationships
    listing = models.ForeignKey(CropListing, on_delete=models.CASCADE, related_name='bids')
    buyer = models.ForeignKey(Buyer, on_delete=models.CASCADE, related_name='bids')
    
    # Bid Details
    bid_amount_per_quintal = models.DecimalField(max_digits=10, decimal_places=2)
    total_bid_amount = models.DecimalField(max_digits=12, decimal_places=2)  # bid_amount * quantity
    
    # Status
    bid_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE', db_index=True)
    is_winning = models.BooleanField(default=False, db_index=True)
    
    # Additional Info
    buyer_notes = models.TextField(blank=True, null=True, help_text="Optional notes from buyer")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'bids'
        verbose_name = 'Bid'
        verbose_name_plural = 'Bids'
        ordering = ['-bid_amount_per_quintal', '-created_at']
        indexes = [
            models.Index(fields=['listing', '-bid_amount_per_quintal']),
            models.Index(fields=['buyer']),
            models.Index(fields=['bid_status']),
            models.Index(fields=['-created_at']),
        ]
        unique_together = []  # Buyers can bid multiple times on same listing
    
    def __str__(self):
        return f"₹{self.bid_amount_per_quintal}/q by {self.buyer.user.full_name} on {self.listing.variety}"
    
    def clean(self):
        """Validate bid before saving"""
        # Check if listing is active
        if not self.listing.is_active():
            raise ValidationError("Cannot bid on inactive or expired listings")
        
        # Check if bid meets minimum price
        if self.bid_amount_per_quintal < self.listing.minimum_price_per_quintal:
            raise ValidationError(
                f"Bid amount must be at least ₹{self.listing.minimum_price_per_quintal}/quintal"
            )
        
        # Check if bid is higher than current highest bid
        if self.listing.current_highest_bid:
            if self.bid_amount_per_quintal <= self.listing.current_highest_bid:
                raise ValidationError(
                    f"Bid must be higher than current highest bid of ₹{self.listing.current_highest_bid}/quintal"
                )
    
    def save(self, *args, **kwargs):
        """Calculate total and update listing"""
        # Calculate total bid amount
        self.total_bid_amount = self.bid_amount_per_quintal * self.listing.quantity_quintals
        
        # Validate before saving
        self.clean()
        
        # Save the bid
        super().save(*args, **kwargs)
        
        # Update listing with new highest bid
        self._update_listing_and_bids()
    
    def _update_listing_and_bids(self):
        """Update listing's current highest bid and manage bid statuses"""
        # Get all active bids for this listing
        all_bids = Bid.objects.filter(
            listing=self.listing,
            bid_status__in=['ACTIVE', 'WINNING']
        ).order_by('-bid_amount_per_quintal', 'created_at')
        
        if all_bids.exists():
            highest_bid = all_bids.first()
            
            # Update listing
            self.listing.current_highest_bid = highest_bid.bid_amount_per_quintal
            self.listing.total_bids_received = all_bids.count()
            self.listing.save(update_fields=['current_highest_bid', 'total_bids_received'])
            
            # Update bid statuses
            for bid in all_bids:
                if bid.id == highest_bid.id:
                    bid.is_winning = True
                    bid.bid_status = 'WINNING'
                else:
                    bid.is_winning = False
                    bid.bid_status = 'OUTBID'
                
                # Use update to avoid recursive saves
                Bid.objects.filter(id=bid.id).update(
                    is_winning=bid.is_winning,
                    bid_status=bid.bid_status
                )


class BidHistory(models.Model):
    """
    Historical tracking of all bid actions for auditing
    """
    ACTION_CHOICES = [
        ('PLACED', 'Bid Placed'),
        ('UPDATED', 'Bid Updated'),
        ('OUTBID', 'Outbid by Another'),
        ('WON', 'Bid Won'),
        ('LOST', 'Bid Lost'),
        ('WITHDRAWN', 'Bid Withdrawn'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bid = models.ForeignKey(Bid, on_delete=models.CASCADE, related_name='history')
    
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    bid_amount = models.DecimalField(max_digits=10, decimal_places=2)
    previous_status = models.CharField(max_length=20, blank=True, null=True)
    new_status = models.CharField(max_length=20, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = 'bid_history'
        verbose_name = 'Bid History'
        verbose_name_plural = 'Bid Histories'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.action} - ₹{self.bid_amount} at {self.created_at}"
