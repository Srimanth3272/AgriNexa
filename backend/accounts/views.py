"""
API Views for authentication
"""
from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import login
from django.utils import timezone
from .models import User, Farmer, Buyer
from .serializers import (
    UserRegistrationSerializer, 
    LoginSerializer, 
    OTPVerificationSerializer,
    UserSerializer,
    FarmerProfileSerializer,
    BuyerProfileSerializer,
    ResendOTPSerializer
)
from .utils import create_otp, send_otp_sms, verify_otp


class RegisterView(APIView):
    """
    User registration endpoint
    POST /api/v1/auth/register
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate and send OTP
            otp = create_otp(user.phone_number)
            send_otp_sms(user.phone_number, otp.otp_code)
            
            return Response({
                'success': True,
                'message': 'Registration successful. OTP sent to phone.',
                'data': {
                    'user_id': str(user.id),
                    'phone_number': user.phone_number,
                    'verification_status': 'PENDING_OTP'
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)


class VerifyOTPView(APIView):
    """
    OTP verification endpoint
    POST /api/v1/auth/verify-otp
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = OTPVerificationSerializer(data=request.data)
        
        if serializer.is_valid():
            phone_number = serializer.validated_data['phone_number']
            otp_instance = serializer.validated_data['otp_instance']
            
            # Mark OTP as verified
            otp_instance.is_verified = True
            otp_instance.save()
            
            # Update user verification status (phone verified, but not admin verified yet)
            try:
                user = User.objects.get(phone_number=phone_number)
                # Note: is_verified will be set to True only after admin approval
                user.save()
                
                return Response({
                    'success': True,
                    'message': 'Phone verified successfully',
                    'data': {
                        'user_id': str(user.id),
                        'is_phone_verified': True
                    }
                }, status=status.HTTP_200_OK)
            except User.DoesNotExist:
                return Response({
                    'success': False,
                    'error': {
                        'code': 'USER_NOT_FOUND',
                        'message': 'User not found for this phone number'
                    }
                }, status=status.HTTP_404_NOT_FOUND)
        
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)


class ResendOTPView(APIView):
    """
    Resend OTP endpoint
    POST /api/v1/auth/resend-otp
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = ResendOTPSerializer(data=request.data)
        
        if serializer.is_valid():
            phone_number = serializer.validated_data['phone_number']
            
            # Generate new OTP
            otp = create_otp(phone_number)
            send_otp_sms(phone_number, otp.otp_code)
            
            return Response({
                'success': True,
                'message': 'OTP resent successfully',
                'data': {
                    'phone_number': phone_number,
                    'expires_in_minutes': 5
                }
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    User login endpoint
    POST /api/v1/auth/login
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Update last login
            user.last_login = timezone.now()
            user.save(update_fields=['last_login'])
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'success': True,
                'message': 'Login successful',
                'data': {
                    'user_id': str(user.id),
                    'phone_number': user.phone_number,
                    'full_name': user.full_name,
                    'user_type': user.user_type,
                    'is_verified': user.is_verified,
                    'access_token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                    'expires_in': 86400  # 24 hours in seconds
                }
            }, status=status.HTTP_200_OK)
        
        return Response({
            'success': False,
            'error': {
                'code': 'AUTHENTICATION_FAILED',
                'message': 'Invalid credentials',
                'details': serializer.errors
            }
        }, status=status.HTTP_401_UNAUTHORIZED)


class RefreshTokenView(APIView):
    """
    Refresh JWT token endpoint
    POST /api/v1/auth/refresh
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        refresh_token = request.data.get('refresh_token')
        
        if not refresh_token:
            return Response({
                'success': False,
                'error': {
                    'code': 'MISSING_TOKEN',
                    'message': 'Refresh token is required'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            refresh = RefreshToken(refresh_token)
            
            return Response({
                'success': True,
                'data': {
                    'access_token': str(refresh.access_token),
                    'expires_in': 86400
                }
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'success': False,
                'error': {
                    'code': 'INVALID_TOKEN',
                    'message': 'Invalid or expired refresh token'
                }
            }, status=status.HTTP_401_UNAUTHORIZED)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Get/Update user profile
    GET/PATCH /api/v1/profile
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user


class FarmerProfileView(APIView):
    """
    Create/Update farmer profile
    POST/PATCH /api/v1/farmers/profile
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        if request.user.user_type != 'FARMER':
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Only farmers can create farmer profiles'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Check if profile already exists
        if hasattr(request.user, 'farmer_profile'):
            return Response({
                'success': False,
                'error': {
                    'code': 'PROFILE_EXISTS',
                    'message': 'Farmer profile already exists. Use PATCH to update.'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = FarmerProfileSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            
            return Response({
                'success': True,
                'message': 'Farmer profile created successfully. Pending admin verification.',
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request):
        if not hasattr(request.user, 'farmer_profile'):
            return Response({
                'success': False,
                'error': {
                    'code': 'PROFILE_NOT_FOUND',
                    'message': 'Farmer profile not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = FarmerProfileSerializer(request.user.farmer_profile)
        return Response({
            'success': True,
            'data': serializer.data
        }, status=status.HTTP_200_OK)


class BuyerProfileView(APIView):
    """
    Create/Update buyer profile
    POST/PATCH /api/v1/buyers/profile
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        if request.user.user_type != 'BUYER':
            return Response({
                'success': False,
                'error': {
                    'code': 'FORBIDDEN',
                    'message': 'Only buyers can create buyer profiles'
                }
            }, status=status.HTTP_403_FORBIDDEN)
        
        # Check if profile already exists
        if hasattr(request.user, 'buyer_profile'):
            return Response({
                'success': False,
                'error': {
                    'code': 'PROFILE_EXISTS',
                    'message': 'Buyer profile already exists. Use PATCH to update.'
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = BuyerProfileSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            
            return Response({
                'success': True,
                'message': 'Buyer profile created successfully. Pending admin verification.',
                'data': serializer.data
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request):
        if not hasattr(request.user, 'buyer_profile'):
            return Response({
                'success': False,
                'error': {
                    'code': 'PROFILE_NOT_FOUND',
                    'message': 'Buyer profile not found'
                }
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = BuyerProfileSerializer(request.user.buyer_profile)
        return Response({
            'success': True,
            'data': serializer.data
        }, status=status.HTTP_200_OK)
