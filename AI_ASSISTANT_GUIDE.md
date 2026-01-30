# AI Assistant Guide for AgriNexa

> **Purpose**: This document provides comprehensive context for AI assistants working on the AgriNexa codebase. It explains the system architecture, codebase conventions, development workflows, and common patterns to help AI agents quickly understand and contribute to the project.

## 📋 Table of Contents

1. [Project Context](#project-context)
2. [System Architecture](#system-architecture)
3. [Codebase Structure](#codebase-structure)
4. [Key Models and Relationships](#key-models-and-relationships)
5. [API Patterns](#api-patterns)
6. [Frontend Architecture](#frontend-architecture)
7. [Common Tasks](#common-tasks)
8. [Debugging Guide](#debugging-guide)
9. [Important Conventions](#important-conventions)

---

## 1. Project Context

### What is AgriNexa?

AgriNexa is a B2B agricultural marketplace platform that connects paddy farmers with rice mill buyers in India. It solves the problem of middleman exploitation by providing:

- **Direct farmer-buyer connections**
- **Transparent pricing through bidding**
- **Quality assurance mechanisms**
- **Secure payment processing**
- **Logistics coordination**

### Business Domain

- **Primary Crop**: Paddy (rice before milling)
- **Sellers**: Small to medium farmers (2-50 acres)
- **Buyers**: Rice mills, exporters, traders
- **Geography**: India (initial focus: Punjab, Haryana)
- **Pricing Unit**: Rupees per quintal (100 kg)

### Current Development Stage

**Version**: 0.1.0 (MVP Development)

**Completed Modules**:
- ✅ User authentication (Phone + OTP)
- ✅ User profiles (Farmer/Buyer)
- ✅ Crop listings
- ✅ Basic bidding system

**In Progress**:
- 🚧 Real-time notifications
- 🚧 Payment integration
- 🚧 Logistics tracking

---

## 2. System Architecture

### High-Level Architecture

```
┌─────────────┐          ┌─────────────┐          ┌─────────────┐
│   Frontend  │          │   Backend   │          │  External   │
│  React+TS   │◄────────►│  Django REST│◄────────►│  Services   │
│  (Vite)     │   HTTP   │  Framework  │   API    │             │
└─────────────┘          └─────────────┘          └─────────────┘
                                │                         │
                                │                         │
                         ┌──────┼──────┐         ┌────────┼────────┐
                         │             │         │                 │
                    ┌────▼─────┐ ┌────▼────┐   ┌▼──────────┐ ┌───▼──────┐
                    │PostgreSQL│ │  Redis  │   │ Razorpay  │ │  Twilio  │
                    │          │ │ (Celery)│   │ (Payment) │ │  (SMS)   │
                    └──────────┘ └─────────┘   └───────────┘ └──────────┘
```

### Backend Architecture

**Framework**: Django 4.2.9 + Django REST Framework 3.14.0

**Core Apps**:
1. **accounts** - User authentication, profiles (User, Farmer, Buyer)
2. **listings** - Crop listings, quality reports, market prices
3. **bidding** - Bidding engine, bid management
4. **transactions** - Payments, escrow, settlements
5. **logistics** - Delivery tracking, shipments
6. **notifications** - SMS, push notifications, email
7. **admin_panel** - Admin operations, user verification

**Key Technologies**:
- **Authentication**: JWT (djangorestframework-simplejwt)
- **API Documentation**: drf-spectacular (Swagger/OpenAPI)
- **Background Tasks**: Celery + Redis
- **File Storage**: Local (dev) / AWS S3 (production)
- **Database**: PostgreSQL (production) / SQLite (development)

### Frontend Architecture

**Framework**: React 19.2.0 with TypeScript

**Structure**:
```
src/
├── pages/              # Page components (auth, farmer, buyer)
├── services/           # API service layer (axios)
├── App.tsx             # Main app with React Router
├── main.tsx            # Entry point
└── index.css           # Global styles
```

**Routing**: React Router DOM 7.12.0
**Forms**: React Hook Form 7.71.1
**HTTP**: Axios 1.13.2

---

## 3. Codebase Structure

### Backend Module Pattern

Each Django app follows this structure:

```
app_name/
├── models.py           # Database models
├── serializers.py      # DRF serializers (validation + serialization)
├── views.py            # API endpoints (ViewSets/APIViews)
├── urls.py             # URL routing
├── admin.py            # Django admin configuration
├── tasks.py            # Celery background tasks (optional)
├── permissions.py      # Custom permissions (optional)
└── tests.py            # Unit tests
```

### Frontend Service Pattern

Each backend app has a corresponding service file:

```typescript
// services/authService.ts
import axios from 'axios';

const API_URL = import.meta.env.VITE_API_BASE_URL;

export const authService = {
  register: async (data) => { /* ... */ },
  login: async (data) => { /* ... */ },
  // ...
};
```

---

## 4. Key Models and Relationships

### User Model Hierarchy

```
User (AbstractBaseUser)
├── phone_number (unique identifier)
├── full_name
├── user_type: FARMER | BUYER | ADMIN
├── is_verified (admin approval)
└── related models:
    ├── Farmer (OneToOne)
    └── Buyer (OneToOne)
```

#### User Model
**File**: `backend/accounts/models.py`

```python
class User(AbstractBaseUser, PermissionsMixin):
    id = UUIDField(primary_key=True)
    phone_number = CharField(unique=True)  # Authentication identifier
    full_name = CharField()
    email = EmailField(blank=True)
    user_type = CharField(choices=USER_TYPE_CHOICES)  # FARMER/BUYER/ADMIN
    is_verified = BooleanField(default=False)  # Admin verification
    is_active = BooleanField(default=True)
    aadhaar_number = CharField(unique=True)  # KYC
    pan_number = CharField()
```

#### Farmer Model
**File**: `backend/accounts/models.py`

```python
class Farmer(Model):
    user = OneToOneField(User, related_name='farmer_profile')
    farm_name = CharField()
    farm_address = TextField()
    district = CharField()
    state = CharField()
    farm_size_acres = DecimalField()
    latitude = DecimalField()
    longitude = DecimalField()
    bank_account_number = CharField()  # Encrypted
    bank_ifsc_code = CharField()
    total_listings = IntegerField(default=0)
    successful_transactions = IntegerField(default=0)
    rating = DecimalField(default=0)
```

#### Buyer Model
**File**: `backend/accounts/models.py`

```python
class Buyer(Model):
    user = OneToOneField(User, related_name='buyer_profile')
    business_name = CharField()
    business_type = CharField(choices=BUSINESS_TYPE_CHOICES)
    gst_number = CharField(unique=True)
    fssai_license = CharField()
    business_address = TextField()
    processing_capacity_tons_day = IntegerField()
    total_purchases = IntegerField(default=0)
    total_bids_placed = IntegerField(default=0)
    rating = DecimalField(default=0)
```

### Listing Models

```
CropListing
├── farmer (ForeignKey → Farmer)
├── crop_type (currently fixed: PADDY)
├── variety (e.g., Basmati 1121)
├── quantity_quintals
├── minimum_price_per_quintal
├── listing_status: DRAFT | ACTIVE | BIDDING_CLOSED | SOLD | EXPIRED
├── auction_end_date
└── related models:
    └── QualityReport (OneToOne)
```

#### CropListing Model
**File**: `backend/listings/models.py`

```python
class CropListing(Model):
    farmer = ForeignKey(Farmer, related_name='listings')
    crop_type = CharField(default='PADDY')
    variety = CharField()
    quantity_quintals = DecimalField()
    minimum_price_per_quintal = DecimalField()
    current_highest_bid = DecimalField(null=True)
    listing_status = CharField(choices=STATUS_CHOICES)
    auction_end_date = DateTimeField()
    quality_grade = CharField(choices=['A', 'B', 'C'])
    moisture_content_percent = DecimalField()
    broken_grain_percent = DecimalField()
    has_quality_report = BooleanField(default=False)
    photos = JSONField(default=list)  # Array of image URLs
```

#### QualityReport Model
**File**: `backend/listings/models.py`

```python
class QualityReport(Model):
    listing = OneToOneField(CropListing, related_name='quality_report')
    report_type = CharField(choices=['SELF_DECLARED', 'LAB_TESTED', 'AI_ANALYZED'])
    quality_grade = CharField(choices=['A', 'B', 'C'])
    moisture_content_percent = DecimalField()
    broken_grain_percent = DecimalField()
    foreign_matter_percent = DecimalField()
    lab_name = CharField(blank=True)
    lab_certificate_url = URLField(blank=True)
```

### Bidding Models

**File**: `backend/bidding/models.py`

```python
class Bid(Model):
    listing = ForeignKey(CropListing, related_name='bids')
    buyer = ForeignKey(Buyer, related_name='bids')
    bid_amount_per_quintal = DecimalField()
    total_bid_amount = DecimalField()  # quantity * price
    bid_status = CharField(choices=['ACTIVE', 'WITHDRAWN', 'REJECTED', 'ACCEPTED'])
    is_auto_bid = BooleanField(default=False)
```

---

## 5. API Patterns

### Authentication Flow

1. **Registration**: `POST /api/v1/auth/register`
   - Input: phone_number, full_name, user_type, password
   - Output: user_id, verification_status
   - Side Effect: Sends OTP via SMS

2. **OTP Verification**: `POST /api/v1/auth/verify-otp`
   - Input: phone_number, otp_code
   - Output: verification confirmation

3. **Login**: `POST /api/v1/auth/login`
   - Input: phone_number, password
   - Output: access_token, refresh_token, user_type
   - Frontend stores tokens in localStorage

4. **Token Refresh**: `POST /api/v1/auth/refresh`
   - Input: refresh_token
   - Output: new access_token

### API Response Format

**Success Response**:
```json
{
  "success": true,
  "message": "Operation successful",
  "data": { /* ... */ }
}
```

**Error Response**:
```json
{
  "success": false,
  "message": "Error message",
  "errors": { /* field-specific errors */ }
}
```

### Common URL Patterns

```
/api/v1/auth/                    # Authentication endpoints
/api/v1/farmers/                 # Farmer operations
/api/v1/buyers/                  # Buyer operations
/api/v1/listings/                # Crop listings
/api/v1/bidding/                 # Bidding operations
/api/v1/transactions/            # Payments & transactions
```

### Serializer Patterns

**File**: `backend/accounts/serializers.py`

```python
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'phone_number', 'full_name', 'user_type', ...]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def create(self, validated_data):
        # Custom creation logic
        pass
```

---

## 6. Frontend Architecture

### Service Layer Pattern

All API calls go through service files:

**File**: `frontend/src/services/authService.ts`

```typescript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

export const authService = {
  register: async (userData: RegisterData) => {
    const response = await axios.post(`${API_BASE_URL}/api/v1/auth/register`, userData);
    return response.data;
  },
  
  login: async (credentials: LoginData) => {
    const response = await axios.post(`${API_BASE_URL}/api/v1/auth/login`, credentials);
    // Store tokens
    if (response.data.success) {
      localStorage.setItem('access_token', response.data.data.access_token);
      localStorage.setItem('user_type', response.data.data.user_type.toLowerCase());
    }
    return response.data;
  }
};
```

### Routing Pattern

**File**: `frontend/src/App.tsx`

```typescript
<Routes>
  {/* Public routes */}
  <Route path="/login" element={<LoginPage />} />
  <Route path="/register" element={<RegisterPage />} />
  
  {/* Protected routes */}
  <Route path="/farmer/dashboard" element={
    <ProtectedRoute userType="farmer">
      <FarmerDashboard />
    </ProtectedRoute>
  } />
</Routes>
```

### Protected Route Component

```typescript
function ProtectedRoute({ children, userType }) {
  const isAuthenticated = !!localStorage.getItem('access_token');
  const currentUserType = localStorage.getItem('user_type');
  
  if (!isAuthenticated) return <Navigate to="/login" />;
  if (userType && currentUserType !== userType) {
    return <Navigate to={`/${currentUserType}/dashboard`} />;
  }
  
  return <>{children}</>;
}
```

---

## 7. Common Tasks

### Adding a New API Endpoint

1. **Create Model** (if needed): `backend/app_name/models.py`
2. **Create Serializer**: `backend/app_name/serializers.py`
3. **Create View**: `backend/app_name/views.py`
4. **Add URL Route**: `backend/app_name/urls.py`
5. **Create Frontend Service**: `frontend/src/services/appNameService.ts`
6. **Update Page/Component**: Use the service in your React component

### Running Migrations

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
```

### Creating a Superuser

```bash
python manage.py createsuperuser
# Phone: +919876543210
# Full Name: Admin User
# User Type: ADMIN
```

### Testing an API Endpoint

Using the backend API testing guide (`backend/API_TESTING.md`):

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"phone_number":"+919876543210","full_name":"Test User","user_type":"FARMER","password":"Test123!"}'
```

---

## 8. Debugging Guide

### Backend Debugging

**Check logs**:
```bash
# Django development server output
python manage.py runserver

# For detailed database queries
# Add to settings.py: LOGGING configuration
```

**Django Admin Panel**:
- URL: `http://localhost:8000/admin/`
- View all models, test data, user accounts

**API Documentation**:
- Swagger UI: `http://localhost:8000/api/docs/`
- Test endpoints interactively

### Frontend Debugging

**Browser Console**:
- Check Network tab for API responses
- Look for localStorage tokens
- Check React DevTools

**Common Issues**:
1. **CORS errors**: Check `backend/agrobid_backend/settings.py` → `CORS_ALLOWED_ORIGINS`
2. **Authentication errors**: Verify token in localStorage
3. **API 404**: Check frontend `VITE_API_BASE_URL` matches backend URL

---

## 9. Important Conventions

### Code Style

**Backend (Python)**:
- Follow PEP 8
- Use snake_case for variables/functions
- Use PascalCase for classes
- Docstrings for all models and complex functions

**Frontend (TypeScript)**:
- Use camelCase for variables/functions
- Use PascalCase for components
- Type all function parameters and returns

### Database Conventions

- Use `UUIDField` for primary keys (not auto-incrementing IDs)
- Always add database indexes for foreign keys and frequently queried fields
- Use `db_index=True` for fields used in filters/lookups
- Encrypt sensitive fields (bank_account_number, aadhaar_number) in production

### API Conventions

- All API endpoints return JSON
- Use HTTP status codes correctly (200, 201, 400, 401, 404, 500)
- Consistent response format: `{success, message, data}`
- Use pagination for list endpoints (default: 20 items per page)

### Naming Conventions

- **Models**: Singular (User, Farmer, CropListing)
- **Database tables**: Plural, snake_case (users, farmers, crop_listings)
- **URLs**: Plural, kebab-case (`/api/v1/crop-listings/`)
- **Serializers**: `<Model>Serializer` (UserSerializer, FarmerSerializer)
- **ViewSets**: `<Model>ViewSet` (UserViewSet, ListingViewSet)

---

## 🚨 Critical Notes for AI Assistants

### API Field Naming

**IMPORTANT**: The backend and frontend have had field naming inconsistencies. Always verify field names by:

1. Checking the serializer first (`backend/app/serializers.py`)
2. Checking the actual API response in `backend/API_TESTING.md`
3. Testing with the Swagger UI before implementing in frontend

**Common Mismatches**:
- Backend: `user_type` ↔️ Frontend: `userType` (always use snake_case in API, camelCase in TS)
- Backend: `crop_listing_id` ↔️ Frontend: `cropListingId`

### Authentication Headers

All protected endpoints require:
```typescript
headers: {
  'Authorization': `Bearer ${localStorage.getItem('access_token')}`
}
```

### User Type Handling

The backend stores `user_type` as uppercase (`FARMER`, `BUYER`), but frontend stores as lowercase (`farmer`, `buyer`) for routing. Transform appropriately:

```typescript
// After login
const userType = response.data.user_type.toLowerCase(); // FARMER → farmer
localStorage.setItem('user_type', userType);
```

### Environment Variables

- Never commit `.env` files
- Always provide `.env.example` with dummy values
- Frontend env vars must start with `VITE_` prefix
- Backend uses `python-decouple` for `.env` access

---

## 📚 Additional Resources

- **Django REST Framework Docs**: https://www.django-rest-framework.org/
- **React Router Docs**: https://reactrouter.com/
- **DRF Spectacular (API Docs)**: https://drf-spectacular.readthedocs.io/
- **Celery Docs**: https://docs.celeryproject.org/

---

**Last Updated**: January 30, 2026  
**For AI Assistants**: When working on this codebase, always:
1. Check this guide first for conventions
2. Review existing similar code before implementing
3. Test API endpoints before integrating with frontend
4. Update this guide if you discover new patterns or conventions
