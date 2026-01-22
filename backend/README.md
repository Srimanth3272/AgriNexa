# AgroBid Exchange System - Backend

Django REST Framework backend for the AgroBid Exchange Platform connecting paddy farmers with rice mill buyers.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 15+ (or use SQLite for development)
- Redis 7+ (for Celery)

### Installation

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment variables:**
   ```bash
   copy .env.example .env
   # Edit .env with your configuration
   ```

4. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   # Phone: +919876543210
   # Full Name: Admin User
   # User Type: ADMIN
   ```

6. **Start development server:**
   ```bash
   python manage.py runserver
   ```

Visit: `http://localhost:8000/admin`

---

## 🐳 Docker Setup (Recommended)

```bash
# Start all services (PostgreSQL, Redis, Django, Celery)
docker-compose up --build

# Run migrations in container
docker-compose exec backend python manage.py migrate

# Create superuser in container
docker-compose exec backend python manage.py createsuperuser
```

---

## 📦 Project Structure

```
backend/
├── agrobid_backend/         # Django project settings
│   ├── settings.py          # Configuration
│   ├── urls.py              # Main URL routing
│   ├── celery.py            # Celery configuration
│   └── utils.py             # Shared utilities
├── accounts/                # User authentication & profiles
│   ├── models.py            # User, Farmer, Buyer models
│   ├── serializers.py       # DRF serializers
│   ├── views.py             # API endpoints
│   └── urls.py              # App URL routing
├── listings/                # Crop listings
├── bidding/                 # Bidding engine
├── transactions/            # Payments & escrow
├── logistics/               # Delivery tracking
├── notifications/           # SMS & push notifications
├── admin_panel/             # Admin APIs
└── manage.py                # Django management
```

---

## 🔑 Environment Variables

Key variables in `.env`:

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/agrobid_db

# Redis (for Celery & caching)
REDIS_URL=redis://localhost:6379/0

# Payment Gateway
RAZORPAY_KEY_ID=rzp_test_xxx
RAZORPAY_KEY_SECRET=xxx

# SMS Gateway
TWILIO_ACCOUNT_SID=xxx
TWILIO_AUTH_TOKEN=xxx
```

---

## 🧪 Testing

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test accounts

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

---

## 📝 API Documentation

Once the server is running:
- **Swagger UI:** `http://localhost:8000/api/docs/`
- **ReDoc:** `http://localhost:8000/api/redoc/`

---

## 🛠️ Development Commands

```bash
# Create new app
python manage.py startapp app_name

# Make migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic

# Start Celery worker (in separate terminal)
celery -A agrobid_backend worker -l info

# Start Celery beat (scheduler)
celery -A agrobid_backend beat -l info
```

---

## 🔒 Security Notes

- Never commit `.env` file
- Change `SECRET_KEY` in production
- Set `DEBUG=False` in production
- Use strong passwords for database and admin
- Enable HTTPS in production
- Encrypt sensitive data (bank accounts, Aadhaar)

---

## 📚 Next Steps

1. Test user registration API
2. Implement farmer/buyer profile creation
3. Build croplistings module
4. Integrate payment gateway
5. Setup Celery for auction automation

---

## 🐛 Troubleshooting

**Database connection error:**
```bash
# Check PostgreSQL is running
docker-compose ps

# View logs
docker-compose logs db
```

**Celery not working:**
```bash
# Check Redis is running
docker-compose ps redis

# Test Redis connection
redis-cli ping
```

---

## 📄 License

Proprietary - AgroBid Exchange System

---

**Version:** 0.1.0 (MVP Development)  
**Last Updated:** January 22, 2026
