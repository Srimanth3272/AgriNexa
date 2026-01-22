"""
Unit tests for authentication APIs
"""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from accounts.models import User, Farmer, Buyer, OTPVerification
from django.utils import timezone


class AuthenticationTests(TestCase):
    """
    Test suite for authentication endpoints
    """
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = '/api/v1/auth/register'
        self.login_url = '/api/v1/auth/login'
        self.verify_otp_url = '/api/v1/auth/verify-otp'
        
    def test_register_farmer_success(self):
        """Test successful farmer registration"""
        data = {
            'phone_number': '+919876543210',
            'full_name': 'Test Farmer',
            'email': 'farmer@test.com',
            'user_type': 'FARMER',
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!'
        }
        
        response = self.client.post(self.register_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        self.assertEqual(response.data['data']['phone_number'], '+919876543210')
        
        # Verify user was created
        user = User.objects.get(phone_number='+919876543210')
        self.assertEqual(user.full_name, 'Test Farmer')
        self.assertEqual(user.user_type, 'FARMER')
        self.assertFalse(user.is_verified)  # Not yet verified by admin
        
    def test_register_duplicate_phone(self):
        """Test registration with duplicate phone number"""
        # Create first user
        User.objects.create_user(
            phone_number='+919876543210',
            full_name='Existing User',
            user_type='FARMER',
            password='TestPass123!'
        )
        
        # Try to register with same phone number
        data = {
            'phone_number': '+919876543210',
            'full_name': 'New User',
            'user_type': 'BUYER',
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!'
        }
        
        response = self.client.post(self.register_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data['success'])
        
    def test_register_password_mismatch(self):
        """Test registration with mismatched passwords"""
        data = {
            'phone_number': '+919876543210',
            'full_name': 'Test User',
            'user_type': 'FARMER',
            'password': 'TestPass123!',
            'password_confirm': 'DifferentPass123!'
        }
        
        response = self.client.post(self.register_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('password', response.data['error']['details'])
        
    def test_verify_otp_success(self):
        """Test successful OTP verification"""
        # Create user
        user = User.objects.create_user(
            phone_number='+919876543210',
            full_name='Test User',
            user_type='FARMER',
            password='TestPass123!'
        )
        
        # Create OTP
        otp = OTPVerification.objects.create(
            phone_number='+919876543210',
            otp_code='123456',
            expires_at=timezone.now() + timezone.timedelta(minutes=5)
        )
        
        data = {
            'phone_number': '+919876543210',
            'otp_code': '123456'
        }
        
        response = self.client.post(self.verify_otp_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertTrue(response.data['data']['is_phone_verified'])
        
        # Verify OTP was marked as verified
        otp.refresh_from_db()
        self.assertTrue(otp.is_verified)
        
    def test_login_success(self):
        """Test successful login"""
        # Create user
        user = User.objects.create_user(
            phone_number='+919876543210',
            full_name='Test User',
            user_type='FARMER',
            password='TestPass123!'
        )
        
        data = {
            'phone_number': '+919876543210',
            'password': 'TestPass123!'
        }
        
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['success'])
        self.assertIn('access_token', response.data['data'])
        self.assertIn('refresh_token', response.data['data'])
        
    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        # Create user
        User.objects.create_user(
            phone_number='+919876543210',
            full_name='Test User',
            user_type='FARMER',
            password='TestPass123!'
        )
        
        data = {
            'phone_number': '+919876543210',
            'password': 'WrongPassword!'
        }
        
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(response.data['success'])


class ProfileTests(TestCase):
    """
    Test suite for profile management
    """
    
    def setUp(self):
        self.client = APIClient()
        
        # Create farmer user
        self.farmer_user = User.objects.create_user(
            phone_number='+919876543210',
            full_name='Test Farmer',
            user_type='FARMER',
            password='TestPass123!'
        )
        
        # Create buyer user
        self.buyer_user = User.objects.create_user(
            phone_number='+919876543211',
            full_name='Test Buyer',
            user_type='BUYER',
            password='TestPass123!'
        )
        
    def test_create_farmer_profile(self):
        """Test farmer profile creation"""
        self.client.force_authenticate(user=self.farmer_user)
        
        data = {
            'farm_address': 'Test Farm Address',
            'district': 'Ludhiana',
            'state': 'Punjab',
            'pin_code': '141001',
            'farm_size_acres': 10.5
        }
        
        response = self.client.post('/api/v1/farmers/profile', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        
        # Verify profile was created
        self.assertTrue(hasattr(self.farmer_user, 'farmer_profile'))
        
    def test_create_buyer_profile(self):
        """Test buyer profile creation"""
        self.client.force_authenticate(user=self.buyer_user)
        
        data = {
            'business_name': 'Test Rice Mill',
            'business_type': 'RICE_MILL',
            'gst_number': '24ABCDE1234F1Z5',
            'business_address': 'Test Address',
            'district': 'Ludhiana',
            'state': 'Punjab',
            'pin_code': '141001'
        }
        
        response = self.client.post('/api/v1/buyers/profile', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['success'])
        
        # Verify profile was created
        self.assertTrue(hasattr(self.buyer_user, 'buyer_profile'))
