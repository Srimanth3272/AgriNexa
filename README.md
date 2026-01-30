# AgriNexa - Agricultural Marketplace Platform

> **AI Assistant Note**: This is a comprehensive agricultural B2B marketplace platform connecting paddy farmers with rice mill buyers. The system uses Django REST Framework backend with React TypeScript frontend. See [AI_ASSISTANT_GUIDE.md](./AI_ASSISTANT_GUIDE.md) for detailed context.

## 🌾 Project Overview

**AgriNexa** (formerly AgroBid Exchange) is a digital marketplace platform designed to connect paddy farmers directly with rice mill buyers in India. The platform eliminates middlemen, ensures fair pricing through a transparent bidding system, and provides quality assurance mechanisms.

### Key Features

- **User Management**: Phone-based authentication for Farmers, Buyers, and Admins
- **Crop Listings**: Farmers create listings with quality reports and photos
- **Bidding System**: Real-time bidding platform for buyers
- **Quality Assurance**: Self-declared, lab-tested, and AI-analyzed quality reports
- **Transactions**: Secure payment processing with escrow
- **Logistics**: Delivery tracking and coordination
- **Notifications**: SMS and push notifications for important events

### Technology Stack

#### Backend
- **Framework**: Django 4.2.9 + Django REST Framework 3.14.0
- **Database**: PostgreSQL 15+ (SQLite for development)
- **Authentication**: JWT (Simple JWT)
- **Task Queue**: Celery + Redis
- **Payment**: Razorpay integration
- **SMS**: Twilio integration
- **API Docs**: drf-spectacular (Swagger/OpenAPI)

#### Frontend
- **Framework**: React 19.2.0 with TypeScript
- **Build Tool**: Vite 7.2.4
- **Routing**: React Router DOM 7.12.0
- **Forms**: React Hook Form 7.71.1
- **HTTP Client**: Axios 1.13.2
- **Icons**: React Icons 5.5.0

## 📁 Project Structure

```
AgriNexa/
├── backend/                    # Django REST Framework backend
│   ├── agrobid_backend/        # Main Django project
│   │   ├── settings.py         # Django configuration
│   │   ├── urls.py             # Root URL routing
│   │   ├── celery.py           # Celery task queue config
│   │   └── utils.py            # Shared utilities
│   ├── accounts/               # User authentication & profiles
│   │   ├── models.py           # User, Farmer, Buyer models
│   │   ├── serializers.py      # DRF serializers
│   │   ├── views.py            # API endpoints
│   │   └── urls.py             # Account routes
│   ├── listings/               # Crop listings module
│   │   ├── models.py           # CropListing, QualityReport models
│   │   ├── serializers.py      # Listing serializers
│   │   ├── views.py            # Listing CRUD endpoints
│   │   └── urls.py             # Listing routes
│   ├── bidding/                # Bidding engine
│   │   ├── models.py           # Bid, BidHistory models
│   │   └── views.py            # Bidding endpoints
│   ├── transactions/           # Payments & escrow
│   │   ├── models.py           # Transaction models
│   │   └── views.py            # Payment endpoints
│   ├── logistics/              # Delivery tracking
│   │   ├── models.py           # Shipment models
│   │   └── views.py            # Logistics endpoints
│   ├── notifications/          # Notification system
│   │   ├── models.py           # Notification models
│   │   └── tasks.py            # Celery tasks for SMS/push
│   ├── admin_panel/            # Admin APIs
│   │   └── views.py            # Admin operations
│   ├── requirements.txt        # Python dependencies
│   ├── README.md               # Backend setup guide
│   ├── API_TESTING.md          # API testing examples
│   └── manage.py               # Django management
│
└── frontend/                   # React TypeScript frontend
    ├── src/
    │   ├── pages/              # Page components
    │   │   ├── auth/           # Login, Register, OTP pages
    │   │   ├── farmer/         # Farmer dashboard
    │   │   └── buyer/          # Buyer dashboard
    │   ├── services/           # API service layer
    │   │   ├── authService.ts  # Authentication APIs
    │   │   ├── listingService.ts  # Listing APIs
    │   │   └── biddingService.ts  # Bidding APIs
    │   ├── App.tsx             # Main app with routing
    │   ├── main.tsx            # Entry point
    │   └── index.css           # Global styles
    ├── package.json            # Node dependencies
    ├── tsconfig.json           # TypeScript config
    ├── vite.config.ts          # Vite build config
    └── README.md               # Frontend setup guide
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+** (for backend)
- **Node.js 18+** (for frontend)
- **PostgreSQL 15+** (or use SQLite for development)
- **Redis 7+** (for Celery background tasks)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Setup environment
copy .env.example .env
# Edit .env with your configuration

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Start server
python manage.py runserver
```

Backend runs at: `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Setup environment
copy .env.example .env
# Edit .env with API URL

# Start development server
npm run dev
```

Frontend runs at: `http://localhost:5173`

## 📖 Documentation

- **[Backend README](./backend/README.md)** - Detailed backend setup and architecture
- **[Frontend README](./frontend/README.md)** - Frontend development guide
- **[API Testing Guide](./backend/API_TESTING.md)** - API endpoints and testing examples
- **[AI Assistant Guide](./AI_ASSISTANT_GUIDE.md)** - Comprehensive guide for AI agents
- **[Architecture](./ARCHITECTURE.md)** - System architecture and design decisions
- **[Development Setup](./DEVELOPMENT_SETUP.md)** - Complete development environment setup

## 🔑 Core Concepts

### User Types

1. **Farmer** - Creates crop listings, receives bids, manages deliveries
2. **Buyer** - Browses listings, places bids, manages purchases
3. **Admin** - Manages platform, verifies users, resolves disputes

### Workflow

1. **Registration**: Phone-based OTP verification
2. **Profile Creation**: Farmers/Buyers complete KYC and business details
3. **Listing**: Farmers create crop listings with quality reports
4. **Bidding**: Buyers place bids on active listings
5. **Transaction**: Winning bid triggers payment and escrow
6. **Logistics**: Delivery coordination and tracking
7. **Settlement**: Payment released after delivery confirmation

## 🔐 Authentication

The system uses **JWT (JSON Web Tokens)** for authentication:

- Access Token: 24 hours (configurable)
- Refresh Token: 7 days (configurable)
- Phone-based OTP verification during registration

## 🧪 Testing

### Backend Tests
```bash
cd backend
python manage.py test
```

### Frontend Tests
```bash
cd frontend
npm run lint
npm run build  # Type checking
```

## 🐳 Docker Deployment

```bash
# Build and start all services
docker-compose up --build

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser
```

## 📊 API Documentation

Once the backend server is running:

- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`
- **Admin Panel**: `http://localhost:8000/admin/`

## 🌍 Environment Variables

### Backend (.env)

```bash
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:password@localhost:5432/agrinexa_db
REDIS_URL=redis://localhost:6379/0
RAZORPAY_KEY_ID=rzp_test_xxx
RAZORPAY_KEY_SECRET=xxx
TWILIO_ACCOUNT_SID=xxx
TWILIO_AUTH_TOKEN=xxx
```

### Frontend (.env)

```bash
VITE_API_BASE_URL=http://localhost:8000
```

## 🛣️ Roadmap

- [x] User authentication with OTP
- [x] Farmer/Buyer profile management
- [x] Crop listing creation
- [x] Bidding system
- [ ] Real-time bid notifications
- [ ] Payment gateway integration
- [ ] Logistics tracking
- [ ] Mobile app (React Native)
- [ ] AI-powered quality assessment

## 🤝 Contributing

This is a proprietary project. For development guidelines, see:
- [CONTRIBUTING.md](./CONTRIBUTING.md)
- [Development Setup Guide](./DEVELOPMENT_SETUP.md)

## 📄 License

Proprietary - AgriNexa Platform

---

**Current Version**: 0.1.0 (MVP Development)  
**Last Updated**: January 30, 2026  
**Primary Language**: Python (Backend), TypeScript (Frontend)
