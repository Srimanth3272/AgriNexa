# API Testing Collection for AgroBid Exchange

This document contains sample API requests for testing.

## 1. User Registration (Farmer)

**Endpoint:** `POST /api/v1/auth/register`

```json
{
  "phone_number": "+919876543210",
  "full_name": "Rajesh Kumar",
  "email": "rajesh@example.com",
  "user_type": "FARMER",
  "password": "SecurePass123!",
  "password_confirm": "SecurePass123!"
}
```

**Expected Response (201):**
```json
{
  "success": true,
  "message": "Registration successful. OTP sent to phone.",
  "data": {
    "user_id": "uuid-here",
    "phone_number": "+919876543210",
    "verification_status": "PENDING_OTP"
  }
}
```

**Note:** In development mode (USE_TEST_OTP=True), OTP will be printed to console as `123456`

---

## 2. Verify OTP

**Endpoint:** `POST /api/v1/auth/verify-otp`

```json
{
  "phone_number": "+919876543210",
  "otp_code": "123456"
}
```

**Expected Response (200):**
```json
{
  "success": true,
  "message": "Phone verified successfully",
  "data": {
    "user_id": "uuid-here",
    "is_phone_verified": true
  }
}
```

---

## 3. Login

**Endpoint:** `POST /api/v1/auth/login`

```json
{
  "phone_number": "+919876543210",
  "password": "SecurePass123!"
}
```

**Expected Response (200):**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "user_id": "uuid-here",
    "phone_number": "+919876543210",
    "full_name": "Rajesh Kumar",
    "user_type": "FARMER",
    "is_verified": false,
    "access_token": "eyJhbGc...",
    "refresh_token": "eyJhbGc...",
    "expires_in": 86400
  }
}
```

---

## 4. Create Farmer Profile

**Endpoint:** `POST /api/v1/farmers/profile`  
**Headers:** `Authorization: Bearer <access_token>`

```json
{
  "farm_name": "Green Valley Farm",
  "farm_address": "Village Khera, Tehsil Samrala",
  "district": "Ludhiana",
  "state": "Punjab",
  "pin_code": "141114",
  "farm_size_acres": 12.5,
  "latitude": 30.8347,
  "longitude": 76.3959,
  "bank_account_number": "1234567890",
  "bank_ifsc_code": "SBIN0001234",
  "bank_account_name": "Rajesh Kumar"
}
```

**Expected Response (201):**
```json
{
  "success": true,
  "message": "Farmer profile created successfully. Pending admin verification.",
  "data": {
    "id": "uuid-here",
    "farm_name": "Green Valley Farm",
    ...
  }
}
```

---

## 5. Create Buyer Profile

**Endpoint:** `POST /api/v1/buyers/profile`  
**Headers:** `Authorization: Bearer <access_token>`

```json
{
  "business_name": "Modern Rice Mills Pvt Ltd",
  "business_type": "RICE_MILL",
  "gst_number": "24ABCDE1234F1Z5",
  "fssai_license": "12345678901234",
  "business_address": "Industrial Area, Ludhiana",
  "district": "Ludhiana",
  "state": "Punjab",
  "pin_code": "141003",
  "processing_capacity_tons_day": 50,
  "bank_account_number": "9876543210",
  "bank_ifsc_code": "HDFC0001234",
  "bank_account_name": "Modern Rice Mills Pvt Ltd"
}
```

---

## 6. Get User Profile

**Endpoint:** `GET /api/v1/profile`  
**Headers:** `Authorization: Bearer <access_token>`

**Expected Response (200):**
```json
{
  "id": "uuid",
  "phone_number": "+919876543210",
  "full_name": "Rajesh Kumar",
  "email": "rajesh@example.com",
  "user_type": "FARMER",
  "is_verified": false,
  "created_at": "2026-01-22T10:00:00Z"
}
```

---

## 7. Refresh Token

**Endpoint:** `POST /api/v1/auth/refresh`

```json
{
  "refresh_token": "eyJhbGc..."
}
```

**Expected Response (200):**
```json
{
  "success": true,
  "data": {
    "access_token": "new-token-here",
    "expires_in": 86400
  }
}
```

---

## Testing with cURL

### Register
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"phone_number":"+919876543210","full_name":"Rajesh Kumar","user_type":"FARMER","password":"SecurePass123!","password_confirm":"SecurePass123!"}'
```

### Verify OTP
```bash
curl -X POST http://localhost:8000/api/v1/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"phone_number":"+919876543210","otp_code":"123456"}'
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"phone_number":"+919876543210","password":"SecurePass123!"}'
```

---

## Testing with Python requests

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Register
response = requests.post(f"{BASE_URL}/auth/register", json={
    "phone_number": "+919876543210",
    "full_name": "Rajesh Kumar",
    "user_type": "FARMER",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!"
})
print(response.json())

# Verify OTP
response = requests.post(f"{BASE_URL}/auth/verify-otp", json={
    "phone_number": "+919876543210",
    "otp_code": "123456"
})
print(response.json())

# Login
response = requests.post(f"{BASE_URL}/auth/login", json={
    "phone_number": "+919876543210",
    "password": "SecurePass123!"
})
tokens = response.json()['data']
access_token = tokens['access_token']

# Get profile
headers = {"Authorization": f"Bearer {access_token}"}
response = requests.get(f"{BASE_URL}/profile", headers=headers)
print(response.json())
```

---

**Swagger UI:** http://localhost:8000/api/docs/  
**ReDoc:** http://localhost:8000/api/redoc/
