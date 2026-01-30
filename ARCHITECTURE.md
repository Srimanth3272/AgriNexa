# AgriNexa System Architecture

## Overview

AgriNexa is built as a modern, scalable agricultural marketplace platform using a decoupled architecture with Django REST Framework backend and React TypeScript frontend.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Client Layer                              │
├─────────────────────────────────────────────────────────────────────┤
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐   │
│  │   Farmer   │  │   Buyer    │  │   Admin    │  │   Mobile   │   │
│  │   Portal   │  │   Portal   │  │   Panel    │  │    App     │   │
│  │ (React TS) │  │ (React TS) │  │ (React TS) │  │   (RN)     │   │
│  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘   │
└────────┼───────────────┼───────────────┼───────────────┼───────────┘
         │               │               │               │
         └───────────────┴───────────────┴───────────────┘
                              │
                    ┌─────────▼─────────┐
                    │   API Gateway     │
                    │  (HTTPS/TLS)      │
                    │  CORS Configured  │
                    └─────────┬─────────┘
                              │
┌─────────────────────────────▼─────────────────────────────────────┐
│                       Application Layer                            │
├────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │             Django REST Framework Backend                    │ │
│  ├──────────────────────────────────────────────────────────────┤ │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐        │ │
│  │  │Accounts │  │Listings │  │ Bidding │  │  Trans  │        │ │
│  │  │   App   │  │   App   │  │   App   │  │   App   │  ...   │ │
│  │  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘        │ │
│  │       │            │            │            │              │ │
│  │  ┌────┴────────────┴────────────┴────────────┴────────────┐ │ │
│  │  │           Business Logic Layer                         │ │ │
│  │  │  - Models (ORM)                                        │ │ │
│  │  │  - Serializers (Validation)                            │ │ │
│  │  │  - Views (API Endpoints)                               │ │ │
│  │  │  - Permissions (Authorization)                         │ │ │
│  │  └────────────────────────────────────────────────────────┘ │ │
│  └──────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────┘
                              │
         ┌────────────────────┼────────────────────┐
         │                    │                    │
    ┌────▼────┐          ┌────▼────┐         ┌────▼────┐
    │Database │          │  Cache  │         │  Queue  │
    │  Layer  │          │  Layer  │         │  Layer  │
    └─────────┘          └─────────┘         └─────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                      Infrastructure Layer                           │
├─────────────────────────────────────────────────────────────────────┤
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│ │PostgreSQL│ │  Redis   │ │  Celery  │ │   AWS    │ │  CDN     │  │
│ │          │ │  Cache   │ │  Worker  │ │   S3     │ │          │  │
│ └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                      External Services                              │
├─────────────────────────────────────────────────────────────────────┤
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│ │Razorpay  │ │  Twilio  │ │  FCM     │ │ AgMarkNet│ │ Weather  │  │
│ │ Payment  │ │   SMS    │ │  Push    │ │  Prices  │ │   API    │  │
│ └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Frontend (React + TypeScript)

**Technology Stack**:
- React 19.2.0
- TypeScript 5.9.3
- Vite 7.2.4 (Build tool)
- React Router DOM 7.12.0
- Axios 1.13.2

**Structure**:
```
frontend/src/
├── pages/                  # Page-level components
│   ├── auth/               # Authentication pages
│   │   ├── LoginPage.tsx
│   │   ├── RegisterPage.tsx
│   │   └── OTPVerification.tsx
│   ├── farmer/             # Farmer portal pages
│   │   └── FarmerDashboard.tsx
│   └── buyer/              # Buyer portal pages
│       └── BuyerDashboard.tsx
├── services/               # API integration layer
│   ├── authService.ts      # Authentication APIs
│   ├── listingService.ts   # Listing management APIs
│   └── biddingService.ts   # Bidding APIs
├── App.tsx                 # Main application + routing
├── main.tsx                # Entry point
└── index.css               # Global styles
```

**Design Patterns**:
- **Service Layer Pattern**: All API calls abstracted into service modules
- **Protected Routes**: Route guards for authenticated pages
- **Token Management**: JWT tokens stored in localStorage
- **Type Safety**: Full TypeScript coverage for type checking

### 2. Backend (Django REST Framework)

**Technology Stack**:
- Django 4.2.9
- Django REST Framework 3.14.0
- PostgreSQL 15+ (via psycopg2-binary)
- Redis 7+ (Celery broker)
- Celery 5.3.6

**Module Architecture**:

```
backend/
├── agrobid_backend/        # Project configuration
│   ├── settings.py         # Django settings
│   ├── urls.py             # Root URL configuration
│   ├── celery.py           # Celery configuration
│   └── utils.py            # Shared utilities
│
├── accounts/               # User management
│   ├── models.py
│   │   ├── User            # Custom user model
│   │   ├── Farmer          # Farmer profile
│   │   ├── Buyer           # Buyer profile
│   │   └── OTPVerification # OTP storage
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── listings/               # Crop listings
│   ├── models.py
│   │   ├── CropListing     # Main listing model
│   │   ├── QualityReport   # Quality assessment
│   │   └── MarketPrice     # Price reference data
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── bidding/                # Bidding engine
│   ├── models.py
│   │   ├── Bid             # Individual bids
│   │   └── BidHistory      # Audit trail
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── transactions/           # Payment processing
│   ├── models.py
│   │   ├── Transaction     # Payment records
│   │   └── Escrow          # Escrow management
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── logistics/              # Delivery tracking
│   ├── models.py
│   │   ├── Shipment        # Delivery records
│   │   └── DeliveryProof   # POD documents
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── notifications/          # Notification system
│   ├── models.py
│   │   └── Notification    # Notification queue
│   ├── tasks.py            # Celery tasks
│   └── views.py
│
└── admin_panel/            # Admin operations
    ├── views.py
    └── urls.py
```

## Data Architecture

### Database Schema

```mermaid
erDiagram
    User ||--o{ Farmer : "has profile"
    User ||--o{ Buyer : "has profile"
    Farmer ||--|{ CropListing : "creates"
    CropListing ||--o| QualityReport : "has"
    CropListing ||--|{ Bid : "receives"
    Buyer ||--|{ Bid : "places"
    CropListing ||--o| Transaction : "results in"
    Transaction ||--o| Escrow : "uses"
    Transaction ||--o| Shipment : "triggers"
    
    User {
        uuid id PK
        string phone_number UK
        string email
        string full_name
        enum user_type
        boolean is_verified
        string aadhaar_number UK
        string pan_number
    }
    
    Farmer {
        uuid id PK
        uuid user_id FK
        string farm_name
        string district
        decimal farm_size_acres
        decimal latitude
        decimal longitude
        decimal rating
    }
    
    Buyer {
        uuid id PK
        uuid user_id FK
        string business_name
        enum business_type
        string gst_number UK
        decimal rating
    }
    
    CropListing {
        uuid id PK
        uuid farmer_id FK
        string variety
        decimal quantity_quintals
        decimal minimum_price_per_quintal
        enum listing_status
        datetime auction_end_date
        string quality_grade
    }
    
    Bid {
        uuid id PK
        uuid listing_id FK
        uuid buyer_id FK
        decimal bid_amount_per_quintal
        enum bid_status
        datetime created_at
    }
```

### Data Flow

#### User Registration Flow

```
1. User submits registration form
   ↓
2. Backend validates data
   ↓
3. Create User record (is_verified = False)
   ↓
4. Generate OTP (6 digits)
   ↓
5. Send OTP via Twilio SMS
   ↓
6. User submits OTP
   ↓
7. Verify OTP code
   ↓
8. Mark phone as verified
   ↓
9. User completes profile (Farmer/Buyer)
   ↓
10. Admin verifies user (is_verified = True)
```

#### Listing Creation Flow

```
1. Farmer creates listing
   ↓
2. Upload crop photos (S3)
   ↓
3. Add quality report (optional)
   ↓
4. Set minimum price
   ↓
5. Set auction end date
   ↓
6. Publish listing (DRAFT → ACTIVE)
   ↓
7. Notify matching buyers (Celery task)
   ↓
8. Buyers receive SMS/push notifications
```

#### Bidding Flow

```
1. Buyer views active listing
   ↓
2. Submits bid
   ↓
3. Validate bid > current_highest_bid
   ↓
4. Save bid
   ↓
5. Update listing.current_highest_bid
   ↓
6. Notify farmer (Celery task)
   ↓
7. Notify outbid buyers (Celery task)
   ↓
8. On auction end, mark highest bid as winner
   ↓
9. Trigger transaction creation
```

## Authentication & Authorization

### Authentication Method

**JWT (JSON Web Tokens)** using `djangorestframework-simplejwt`

**Token Lifecycle**:
- Access Token: 24 hours (configurable)
- Refresh Token: 7 days (configurable)
- Tokens rotate on refresh (old refresh token invalidated)

**Flow**:
```
1. Login → Receive access_token + refresh_token
2. Store tokens in localStorage (frontend)
3. Include in requests: Authorization: Bearer <access_token>
4. On 401 error → Use refresh_token to get new access_token
5. If refresh fails → Redirect to login
```

### Authorization Levels

**Permission Hierarchy**:
```
ADMIN (highest)
  - Can access all endpoints
  - User verification
  - Dispute resolution
  - Platform analytics

FARMER
  - Create/edit own listings
  - View own bids received
  - Manage own profile
  - Accept/reject bids

BUYER
  - View all active listings
  - Place bids
  - View own bid history
  - Manage own profile

ANONYMOUS (lowest)
  - Registration
  - Login
  - View public listings (read-only)
```

**Implementation**:
```python
# Custom permissions
class IsFarmer(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.user_type == 'FARMER'

class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user == request.user
```

## Scalability Considerations

### Horizontal Scaling

**Stateless Design**:
- No server-side sessions (JWT tokens)
- All state in database or Redis cache
- Can deploy multiple backend instances behind load balancer

**Database Optimization**:
- Database indexes on frequently queried fields
- Query optimization using `select_related()` and `prefetch_related()`
- Database connection pooling via `conn_max_age`

### Caching Strategy

**Redis Caching**:
```python
# Example: Cache market prices
@cache.cache_page(3600)  # 1 hour
def get_market_prices(request):
    # ...
```

**Cache Invalidation**:
- Listing cache: Invalidate on CRUD operations
- User profile cache: Invalidate on profile updates
- Market prices cache: Refresh daily

### Background Tasks

**Celery Tasks**:
- Send SMS/email notifications
- Close expired auctions
- Calculate daily statistics
- Sync market prices from external APIs
- Generate reports

**Task Priority**:
- High: SMS/critical notifications
- Medium: Email notifications
- Low: Analytics, reports

## Security Architecture

### Data Protection

**Encryption at Rest**:
- Sensitive fields encrypted before DB storage
  - Bank account numbers
  - Aadhaar numbers
  - PAN numbers

**Encryption in Transit**:
- HTTPS/TLS for all API communication
- API keys stored in environment variables (never in code)

### Input Validation

**Multi-Layer Validation**:
1. **Frontend**: React Hook Form + Yup schema validation
2. **Backend**: DRF Serializer validation
3. **Database**: Model-level constraints

**Example**:
```python
class ListingSerializer(serializers.ModelSerializer):
    def validate_quantity_quintals(self, value):
        if value <= 0:
            raise serializers.ValidationError("Quantity must be positive")
        if value > 10000:
            raise serializers.ValidationError("Quantity too large")
        return value
```

### Rate Limiting

**DRF Throttling**:
```python
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day',
        'bidding': '50/hour'  # Custom throttle for bid submissions
    }
}
```

## Deployment Architecture

### Development Environment
```
localhost:8000    → Django backend
localhost:5173    → Vite dev server (React)
localhost:6379    → Redis
localhost:5432    → PostgreSQL
```

### Production Environment (Planned)

```
┌─────────────────────────────────────────────┐
│              Load Balancer (Nginx)          │
└──────────────┬──────────────────────────────┘
               │
       ┌───────┴────────┐
       │                │
   ┌───▼───┐       ┌───▼───┐
   │Django │       │Django │      (Gunicorn/Daphne)
   │ App 1 │       │ App 2 │
   └───┬───┘       └───┬───┘
       │                │
       └───────┬────────┘
               │
      ┌────────┼─────────┐
      │                  │
 ┌────▼────┐      ┌─────▼─────┐
 │PostgreSQL│      │   Redis   │
 │ (RDS)    │      │ (ElastiCache)
 └──────────┘      └─────┬─────┘
                         │
                    ┌────▼────┐
                    │ Celery  │
                    │ Workers │
                    └─────────┘
```

**Static Files**: AWS S3 + CloudFront CDN  
**Media Files**: AWS S3  
**Container**: Docker + Docker Compose  
**Orchestration**: Kubernetes/ECS (future)

## Monitoring & Logging

### Application Monitoring

**Tools** (Planned):
- **Sentry**: Error tracking
- **New Relic/DataDog**: Performance monitoring
- **CloudWatch**: Infrastructure monitoring

### Logging Strategy

```python
LOGGING = {
    'version': 1,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/django.log',
        },
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
        },
    },
}
```

## Performance Optimization

### Database Optimization

**Indexing Strategy**:
```python
class CropListing(models.Model):
    class Meta:
        indexes = [
            models.Index(fields=['farmer']),
            models.Index(fields=['listing_status']),
            models.Index(fields=['crop_type', 'variety']),
            models.Index(fields=['-created_at']),
        ]
```

**Query Optimization**:
```python
# Bad
listings = CropListing.objects.all()
for listing in listings:
    print(listing.farmer.user.full_name)  # N+1 query problem

# Good
listings = CropListing.objects.select_related(
    'farmer__user'
).all()
```

### Frontend Optimization

**Code Splitting**:
```typescript
// Lazy load dashboard pages
const FarmerDashboard = lazy(() => import('./pages/farmer/FarmerDashboard'));
```

**Image Optimization**:
- Compress images before S3 upload
- Use WebP format
- Lazy loading for images below fold

---

**Version**: 0.1.0  
**Last Updated**: January 30, 2026
