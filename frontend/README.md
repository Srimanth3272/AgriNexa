# AgriNexa Frontend

React TypeScript frontend for the AgriNexa agricultural marketplace platform.

## 🚀 Quick Start

### Prerequisites
- **Node.js 18+**
- **npm or yarn**

### Installation

```bash
# Install dependencies
npm install

# Copy environment template
copy .env.example .env

# Start development server
npm run dev
```

The app will run at `http://localhost:5173`

## 🛠️ Available Scripts

```bash
npm run dev        # Start Vite development server with HMR
npm run build      # Build for production (includes TypeScript check)
npm run preview    # Preview production build locally
npm run lint       # Run ESLint
```

## 📁 Project Structure

```
src/
├── pages/                  # Page components
│   ├── auth/              # Authentication pages
│   │   ├── LoginPage.tsx           # User login
│   │   ├── RegisterPage.tsx        # User registration
│   │   └── OTPVerification.tsx     # OTP verification
│   ├── farmer/            # Farmer portal
│   │   └── FarmerDashboard.tsx     # Farmer dashboard
│   └── buyer/             # Buyer portal
│       └── BuyerDashboard.tsx      # Buyer dashboard
│
├── services/              # API integration layer
│   ├── authService.ts     # Authentication APIs
│   ├── listingService.ts  # Listing management APIs
│   └── biddingService.ts  # Bidding APIs
│
├── App.tsx                # Main app component + routing
├── App.css                # App-level styles
├── main.tsx               # Application entry point
└── index.css              # Global styles
```

## 🔐 Environment Variables

Create a `.env` file in the frontend directory:

```bash
# Backend API URL
VITE_API_BASE_URL=http://localhost:8000
```

**Note**: All Vite environment variables must be prefixed with `VITE_`

## 🧩 Technology Stack

- **Framework**: React 19.2.0
- **Language**: TypeScript 5.9.3
- **Build Tool**: Vite 7.2.4
- **Routing**: React Router DOM 7.12.0
- **HTTP Client**: Axios 1.13.2
- **Forms**: React Hook Form 7.71.1
- **Icons**: React Icons 5.5.0
- **Schema Validation**: Yup 1.7.1

## 🎨 Styling

- **CSS**: Vanilla CSS (no framework)
- **Approach**: Component-scoped styles + global CSS variables
- **Responsive**: Mobile-first design

### Global CSS Variables

Defined in `src/index.css`:

```css
:root {
  --primary-color: #2ecc71;
  --secondary-color: #3498db;
  --danger-color: #e74c3c;
  --text-color: #2c3e50;
  --background-color: #ecf0f1;
}
```

## 🔑 Authentication Flow

1. **Login**: User enters phone number and password
   - Receives JWT tokens (access + refresh)
   - Tokens stored in localStorage
   - Redirects based on user type (farmer/buyer)

2. **Registration**: New user signs up
   - Phone-based registration
   - OTP verification required
   - Profile completion (farmer/buyer details)

3. **Protected Routes**: Dashboard pages require authentication
   - Checks for valid access token
   - Redirects to login if unauthenticated
   - Role-based routing (farmer → farmer dashboard)

### Token Management

**Storage**: localStorage
```typescript
localStorage.setItem('access_token', token);
localStorage.setItem('user_type', 'farmer'); // lowercase
```

**Usage**: All protected API calls include Authorization header
```typescript
const response = await axios.get('/api/endpoint', {
  headers: {
    Authorization: `Bearer ${localStorage.getItem('access_token')}`
  }
});
```

**Token Refresh**: When access token expires (401 error), use refresh token to get new access token

## 🌐 API Integration

### Service Pattern

All API calls are abstracted into service modules:

**Example**: `src/services/authService.ts`

```typescript
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export const authService = {
  register: async (userData: RegisterData) => {
    const response = await axios.post(
      `${API_BASE_URL}/api/v1/auth/register`,
      userData
    );
    return response.data;
  },
  
  login: async (credentials: LoginData) => {
    const response = await axios.post(
      `${API_BASE_URL}/api/v1/auth/login`,
      credentials
    );
    
    // Store tokens
    if (response.data.success) {
      const { access_token, user_type } = response.data.data;
      localStorage.setItem('access_token', access_token);
      localStorage.setItem('user_type', user_type.toLowerCase());
    }
    
    return response.data;
  },
};
```

### API Response Format

**Success**:
```json
{
  "success": true,
  "message": "Operation successful",
  "data": { /* ... */ }
}
```

**Error**:
```json
{
  "success": false,
  "message": "Error message",
  "errors": { "field": ["error detail"] }
}
```

## 🛣️ Routing

**Public Routes**:
- `/login` - Login page
- `/register` - Registration page
- `/verify-otp` - OTP verification

**Protected Routes**:
- `/farmer/dashboard` - Farmer dashboard (requires farmer role)
- `/buyer/dashboard` - Buyer dashboard (requires buyer role)

**Route Protection**:

```typescript
function ProtectedRoute({ children, userType }: ProtectedRouteProps) {
  const isAuthenticated = !!localStorage.getItem('access_token');
  const currentUserType = localStorage.getItem('user_type');

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (userType && currentUserType !== userType) {
    return <Navigate to={`/${currentUserType}/dashboard`} replace />;
  }

  return <>{children}</>;
}
```

## 📱 Component Guidelines

### Component Structure

```typescript
import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import './ComponentName.css';

interface ComponentProps {
  prop1: string;
  prop2?: number; // Optional prop
}

export default function ComponentName({ prop1, prop2 }: ComponentProps) {
  const [state, setState] = useState<string>('');
  const navigate = useNavigate();

  useEffect(() => {
    // Side effects
  }, []);

  const handleAction = async () => {
    // Event handlers
  };

  return (
    <div className="component-name">
      {/* JSX */}
    </div>
  );
}
```

### TypeScript Best Practices

**Always type**:
- Function parameters
- Function return values
- State variables
- Props interfaces

**Example**:
```typescript
const [users, setUsers] = useState<User[]>([]);

const fetchUsers = async (): Promise<User[]> => {
  const response = await axios.get<ApiResponse<User[]>>('/api/users');
  return response.data.data;
};
```

## 🐛 Debugging

### Browser DevTools

**Console Errors**: Check console for JavaScript errors

**Network Tab**: 
- Verify API calls are reaching correct endpoints
- Check request/response data
- Look for 4xx/5xx status codes

**React DevTools**: 
- Install Chrome/Firefox extension
- Inspect component hierarchy
- View component props and state

### Common Issues

**"API endpoint not found" (404)**:
- Check `VITE_API_BASE_URL` in `.env`
- Verify backend is running on port 8000

**"CORS policy" errors**:
- Backend setting in `settings.py` → `CORS_ALLOWED_ORIGINS`
- Ensure `http://localhost:5173` is allowed

**Authentication issues**:
- Check localStorage for tokens
- Verify tokens haven't expired
- Try logging in again

**Type errors**:
```bash
npm run build  # TypeScript will show all type errors
```

## 🧪 Testing

Currently using manual testing. Future additions:

- **Unit Tests**: Jest + React Testing Library
- **E2E Tests**: Playwright/Cypress
- **Component Tests**: Storybook

### Manual Testing Checklist

- [ ] Registration flow works
- [ ] OTP verification works
- [ ] Login redirects to correct dashboard
- [ ] Protected routes block unauthenticated access
- [ ] API calls include authentication headers
- [ ] Error handling displays user-friendly messages
- [ ] Responsive design works on mobile

## 🚀 Build & Deployment

### Production Build

```bash
npm run build
```

This creates an optimized build in `dist/`:
- Minified JavaScript
- Optimized assets
- Tree-shaking removes unused code

### Preview Production Build

```bash
npm run preview
```

### Deployment (Future)

Planned deployment targets:
- **Vercel** (recommended for Vite apps)
- **Netlify** 
- **AWS S3 + CloudFront**
- **Docker container** (for bundled deployment)

## 📚 Learning Resources

- **React Docs**: https://react.dev/
- **TypeScript Handbook**: https://www.typescriptlang.org/docs/
- **Vite Guide**: https://vite.dev/guide/
- **React Router**: https://reactrouter.com/
- **React Hook Form**: https://react-hook-form.com/

## 🤝 Contributing

See the main [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines.

**Frontend-specific**:
- Follow TypeScript strict mode
- Use functional components (no class components)
- Keep components focused and reusable
- Write JSX with proper indentation
- Use React Hooks appropriately

---

**Version**: 0.1.0  
**Last Updated**: January 30, 2026
