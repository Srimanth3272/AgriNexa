"""
Utility functions for accounts app
"""
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import random
import string
from .models import OTPVerification


def generate_otp(length=6):
    """
    Generate a random numeric OTP
    """
    if settings.USE_TEST_OTP:
        return "123456"  # For testing
    return ''.join(random.choices(string.digits, k=length))


def create_otp(phone_number):
    """
    Create and return OTP for a phone number
    """
    # Invalidate any existing OTPs for this phone number
    OTPVerification.objects.filter(phone_number=phone_number, is_verified=False).update(is_verified=True)
    
    # Generate new OTP
    otp_code = generate_otp()
    expires_at = timezone.now() + timedelta(minutes=5)
    
    otp = OTPVerification.objects.create(
        phone_number=phone_number,
        otp_code=otp_code,
        expires_at=expires_at
    )
    
    return otp


def send_otp_sms(phone_number, otp_code):
    """
    Send OTP via SMS using Twilio
    """
    if settings.USE_TEST_OTP:
        print(f"[TEST MODE] OTP for {phone_number}: {otp_code}")
        return True
    
    try:
        from twilio.rest import Client
        
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=f"Your AgroBid verification code is: {otp_code}. Valid for 5 minutes.",
            from_=settings.TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        
        return message.sid is not None
    except Exception as e:
        print(f"SMS sending failed: {str(e)}")
        return False


def verify_otp(phone_number, otp_code):
    """
    Verify OTP and mark as verified
    """
    try:
        otp = OTPVerification.objects.filter(
            phone_number=phone_number,
            otp_code=otp_code,
            is_verified=False
        ).latest('created_at')
        
        if otp.is_valid():
            otp.is_verified = True
            otp.save()
            return True
        return False
    except OTPVerification.DoesNotExist:
        return False
