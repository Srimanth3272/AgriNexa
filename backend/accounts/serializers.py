"""
DRF Serializers for authentication and user profiles
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, Farmer, Buyer, OTPVerification
from datetime import timedelta
from django.utils import timezone
import random


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration
    """
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ('phone_number', 'full_name', 'email', 'user_type', 'password', 'password_confirm')
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        
        if attrs['user_type'] not in ['FARMER', 'BUYER']:
            raise serializers.ValidationError({"user_type": "Invalid user type. Must be FARMER or BUYER"})
        
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user_type = validated_data['user_type']
        
        user = User.objects.create_user(
            phone_number=validated_data['phone_number'],
            full_name=validated_data['full_name'],
            email=validated_data.get('email', ''),
            user_type=user_type,
            password=validated_data['password']
        )
        
        # Automatically create Farmer or Buyer profile
        from .models import Farmer, Buyer
        
        if user_type == 'FARMER':
            Farmer.objects.create(
                user=user,
                # Set default values - farmer can update later
                farm_size_acres=0,
                state='',
                district='',
                village='',
                pincode=''
            )
        elif user_type == 'BUYER':
            Buyer.objects.create(
                user=user,
                # Set default values - buyer can update later
                business_name='',
                business_type='WHOLESALER',  # Default
                state='',
                city='',
                pincode=''
            )
        
        return user


class OTPVerificationSerializer(serializers.Serializer):
    """
    Serializer for OTP verification
    """
    phone_number = serializers.CharField(max_length=15)
    otp_code = serializers.CharField(max_length=6)
    
    def validate(self, attrs):
        phone_number = attrs.get('phone_number')
        otp_code = attrs.get('otp_code')
        
        try:
            otp = OTPVerification.objects.filter(
                phone_number=phone_number,
                otp_code=otp_code,
                is_verified=False
            ).latest('created_at')
            
            if not otp.is_valid():
                raise serializers.ValidationError("OTP has expired")
            
            attrs['otp_instance'] = otp
        except OTPVerification.DoesNotExist:
            raise serializers.ValidationError("Invalid OTP")
        
        return attrs


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login
    """
    phone_number = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, attrs):
        phone_number = attrs.get('phone_number')
        password = attrs.get('password')
        
        user = authenticate(username=phone_number, password=password)
        
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        
        if not user.is_active:
            raise serializers.ValidationError("Account is deactivated")
        
        attrs['user'] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile
    """
    class Meta:
        model = User
        fields = ('id', 'phone_number', 'full_name', 'email', 'user_type', 
                  'is_verified', 'profile_photo_url', 'created_at')
        read_only_fields = ('id', 'is_verified', 'created_at')


class FarmerProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for farmer profile creation/update
    """
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Farmer
        fields = '__all__'
        read_only_fields = ('id', 'user', 'total_listings', 'successful_transactions', 'rating', 'created_at', 'updated_at')


class BuyerProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for buyer profile creation/update
    """
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Buyer
        fields = '__all__'
        read_only_fields = ('id', 'user', 'total_purchases', 'total_bids_placed', 'rating', 'created_at', 'updated_at')


class ResendOTPSerializer(serializers.Serializer):
    """
    Serializer for resending OTP
    """
    phone_number = serializers.CharField(max_length=15)
