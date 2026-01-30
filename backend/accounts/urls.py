"""
URL routing for accounts app
"""
from django.urls import path
from .views import (
    RegisterView,
    VerifyOTPView,
    ResendOTPView,
    LoginView,
    RefreshTokenView,
    UserProfileView,
    FarmerProfileView,
    BuyerProfileView
)

app_name = 'accounts'

urlpatterns = [
    # Authentication endpoints
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/verify-otp/', VerifyOTPView.as_view(), name='verify-otp'),
    path('auth/resend-otp/', ResendOTPView.as_view(), name='resend-otp'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/refresh/', RefreshTokenView.as_view(), name='refresh-token'),
    
    # User profile endpoints
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    
    # Farmer profile endpoints
    path('farmers/profile/', FarmerProfileView.as_view(), name='farmer-profile'),
    
    # Buyer profile endpoints
    path('buyers/profile/', BuyerProfileView.as_view(), name='buyer-profile'),
]
