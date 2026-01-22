"""
User models for authentication and profiles
"""
import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """
    Custom user manager where phone number is the unique identifier
    """
    def create_user(self, phone_number, password=None, **extra_fields):
        if not phone_number:
            raise ValueError('Phone number is required')
        
        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, phone_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser',True)
        extra_fields.setdefault('is_verified', True)
        extra_fields.setdefault('user_type', 'ADMIN')
        
        return self.create_user(phone_number, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User model with phone number as primary identifier
    """
    USER_TYPE_CHOICES = [
        ('FARMER', 'Farmer'),
        ('BUYER', 'Buyer'),
        ('ADMIN', 'Admin'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone_number = models.CharField(max_length=15, unique=True, db_index=True)
    email = models.EmailField(max_length=255, blank=True, null=True)
    full_name = models.CharField(max_length=255)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    
    # Verification status
    is_verified = models.BooleanField(default=False, db_index=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    # KYC Documents (encrypted in production)
    aadhaar_number = models.CharField(max_length=12, blank=True, null=True, unique=True)
    pan_number = models.CharField(max_length=10, blank=True, null=True)
    
    # Profile
    profile_photo_url = models.URLField(blank=True, null=True)
    
    # Verification documents (JSON stored URLs)
    verification_documents = models.JSONField(default=dict, blank=True)
    
    # Push notification token
    fcm_token = models.CharField(max_length=255, blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['full_name', 'user_type']
    
    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['phone_number']),
            models.Index(fields=['user_type']),
            models.Index(fields=['is_verified']),
        ]
    
    def __str__(self):
        return f"{self.full_name} ({self.phone_number})"


class Farmer(models.Model):
    """
    Extended profile for farmer users
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile')
    
    # Farm Details
    farm_name = models.CharField(max_length=255, blank=True, null=True)
    farm_address = models.TextField()
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    pin_code = models.CharField(max_length=10)
    farm_size_acres = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Geo-coordinates
    latitude = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    
    # Documents
    land_ownership_doc_url = models.URLField(blank=True, null=True)
    
    # Bank Details (encrypted in production)
    bank_account_number = models.CharField(max_length=20, blank=True, null=True)
    bank_ifsc_code = models.CharField(max_length=11, blank=True, null=True)
    bank_account_name = models.CharField(max_length=255, blank=True, null=True)
    
    # Statistics
    total_listings = models.IntegerField(default=0)
    successful_transactions = models.IntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0, db_index=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'farmers'
        verbose_name = 'Farmer'
        verbose_name_plural = 'Farmers'
        indexes = [
            models.Index(fields=['state', 'district']),
            models.Index(fields=['-rating']),
        ]
    
    def __str__(self):
        return f"{self.user.full_name} - {self.farm_name or 'Farmer'}"


class Buyer(models.Model):
    """
    Extended profile for buyer users (rice mills)
    """
    BUSINESS_TYPE_CHOICES = [
        ('RICE_MILL', 'Rice Mill'),
        ('EXPORTER', 'Exporter'),
        ('TRADER', 'Trader'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='buyer_profile')
    
    # Business Details
    business_name = models.CharField(max_length=255)
    business_type = models.CharField(max_length=20, choices=BUSINESS_TYPE_CHOICES)
    gst_number = models.CharField(max_length=15, unique=True, db_index=True)
    fssai_license = models.CharField(max_length=14, blank=True, null=True)
    
    # Address
    business_address = models.TextField()
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    pin_code = models.CharField(max_length=10)
    
    # Capacity
    processing_capacity_tons_day = models.IntegerField(null=True, blank=True)
    
    # Bank Details (encrypted in production)
    bank_account_number = models.CharField(max_length=20, blank=True, null=True)
    bank_ifsc_code = models.CharField(max_length=11, blank=True, null=True)
    bank_account_name = models.CharField(max_length=255, blank=True, null=True)
    
    # Statistics
    total_purchases = models.IntegerField(default=0)
    total_bids_placed = models.IntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0, db_index=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'buyers'
        verbose_name = 'Buyer'
        verbose_name_plural = 'Buyers'
        indexes = [
            models.Index(fields=['gst_number']),
            models.Index(fields=['state', 'district']),
            models.Index(fields=['-rating']),
        ]
    
    def __str__(self):
        return f"{self.business_name} ({self.user.full_name})"


class OTPVerification(models.Model):
    """
    Store OTPs for phone verification
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    phone_number = models.CharField(max_length=15)
    otp_code = models.CharField(max_length=6)
    is_verified = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'otp_verifications'
        indexes = [
            models.Index(fields=['phone_number', 'is_verified']),
        ]
    
    def is_valid(self):
        """Check if OTP is still valid"""
        return not self.is_verified and timezone.now() < self.expires_at
    
    def __str__(self):
        return f"OTP for {self.phone_number}"

