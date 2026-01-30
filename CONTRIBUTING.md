# Contributing to AgriNexa

Thank you for your interest in contributing to AgriNexa! This document provides guidelines and workflows for contributing to the project.

## 📋 Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Workflow](#development-workflow)
4. [Coding Standards](#coding-standards)
5. [Commit Guidelines](#commit-guidelines)
6. [Pull Request Process](#pull-request-process)
7. [Testing Guidelines](#testing-guidelines)

---

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors, regardless of experience level, background, or identity.

### Expected Behavior

- Be respectful and professional
- Focus on constructive feedback
- Accept responsibility for mistakes
- Prioritize what's best for the project and community

---

## Getting Started

### Prerequisites

Before contributing, ensure you have:

- **Python 3.11+** installed
- **Node.js 18+** installed
- **Git** configured with your name and email
- **PostgreSQL** (or use SQLite for simple changes)
- **Redis** (for background task testing)

### Initial Setup

1. **Fork the repository**:
   ```bash
   # On GitHub: Click "Fork" button
   ```

2. **Clone your fork**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/AgriNexa.git
   cd AgriNexa
   ```

3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/Srimanth3272/AgriNexa.git
   ```

4. **Setup backend**:
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   copy .env.example .env
   python manage.py migrate
   ```

5. **Setup frontend**:
   ```bash
   cd ../frontend
   npm install
   copy .env.example .env
   ```

6. **Create a branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```

---

## Development Workflow

### Branch Strategy

We use **feature branching**:

```
main
  └── feature/user-authentication
  └── feature/bidding-system
  └── bugfix/payment-error
  └── hotfix/critical-security-issue
```

**Branch Naming**:
- `feature/` - New features
- `bugfix/` - Bug fixes
- `hotfix/` - Critical production fixes
- `docs/` - Documentation updates
- `refactor/` - Code refactoring

### Typical Workflow

1. **Pull latest changes**:
   ```bash
   git checkout main
   git pull upstream main
   ```

2. **Create feature branch**:
   ```bash
   git checkout -b feature/add-quality-reports
   ```

3. **Make changes**:
   - Write code
   - Test locally
   - Update documentation

4. **Commit changes**:
   ```bash
   git add .
   git commit -m "feat: add quality report model and API"
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/add-quality-reports
   ```

6. **Create Pull Request** on GitHub

---

## Coding Standards

### Backend (Python)

**Style Guide**: PEP 8

**Key Rules**:
```python
# Good
def create_listing(farmer, crop_type, quantity):
    """Create a new crop listing.
    
    Args:
        farmer: Farmer instance
        crop_type: Type of crop (str)
        quantity: Quantity in quintals (Decimal)
        
    Returns:
        CropListing instance
    """
    listing = CropListing.objects.create(
        farmer=farmer,
        crop_type=crop_type,
        quantity_quintals=quantity
    )
    return listing

# Bad
def CreateListing(f,c,q):  # Wrong naming, no docstring
    l = CropListing.objects.create(farmer=f,crop_type=c,quantity_quintals=q)
    return l
```

**Formatting**:
- Use 4 spaces for indentation (no tabs)
- Max line length: 100 characters
- Use snake_case for variables and functions
- Use PascalCase for classes

**Django Conventions**:
```python
# Models
class CropListing(models.Model):  # Singular, PascalCase
    class Meta:
        db_table = 'crop_listings'  # Plural, snake_case
        verbose_name = 'Crop Listing'
        verbose_name_plural = 'Crop Listings'

# Serializers
class CropListingSerializer(serializers.ModelSerializer):
    # Name format: <Model>Serializer
    pass

# Views
class CropListingViewSet(viewsets.ModelViewSet):
    # Name format: <Model>ViewSet
    pass
```

### Frontend (TypeScript)

**Style Guide**: Airbnb TypeScript Style Guide (modified)

**Key Rules**:
```typescript
// Good
interface UserData {
  id: string;
  fullName: string;
  phoneNumber: string;
}

const fetchUserData = async (userId: string): Promise<UserData> => {
  const response = await axios.get(`/api/users/${userId}`);
  return response.data.data;
};

// Bad
function fetchUserData(userId) {  // No type annotations
  return axios.get("/api/users/" + userId)  // String concat, no await
}
```

**Formatting**:
- Use 2 spaces for indentation
- Use camelCase for variables and functions
- Use PascalCase for components and interfaces
- Always add type annotations

**React Conventions**:
```typescript
// Component file: PascalCase.tsx
export default function LoginPage() {
  const [email, setEmail] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  
  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    // ...
  };
  
  return (
    <form onSubmit={handleSubmit}>
      {/* JSX */}
    </form>
  );
}
```

---

## Commit Guidelines

### Commit Message Format

We follow **Conventional Commits**:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, no logic change)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Build process, dependencies, tooling

**Examples**:

```bash
# Feature
git commit -m "feat(listings): add quality report model and API"

# Bug fix
git commit -m "fix(auth): resolve token refresh infinite loop"

# Documentation
git commit -m "docs: update API testing guide with new endpoints"

# Refactoring
git commit -m "refactor(bidding): extract bid validation to separate function"

# Multiple changes (detailed body)
git commit -m "feat(notifications): add SMS and push notification support

- Integrate Twilio for SMS
- Setup FCM for push notifications
- Create Celery tasks for async sending
- Add notification preferences to user model

Closes #123"
```

**Scope** (optional): The module/app affected (accounts, listings, bidding, etc.)

**Subject**:
- Use imperative mood ("add" not "added")
- Don't capitalize first letter
- No period at the end
- Max 50 characters

**Body** (optional):
- Explain WHAT and WHY, not HOW
- Wrap at 72 characters

**Footer** (optional):
- Reference issues: `Closes #123`, `Fixes #456`
- Breaking changes: `BREAKING CHANGE: description`

---

## Pull Request Process

### Before Submitting

**Checklist**:
- [ ] Code follows project coding standards
- [ ] All tests pass
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] Commit messages follow guidelines
- [ ] Branch is up-to-date with main

### Creating a Pull Request

1. **Push your branch**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Open PR on GitHub**:
   - Title: Brief description (following commit convention)
   - Description: Use the PR template

**PR Template**:
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Changes Made
- Added X functionality
- Fixed Y bug
- Updated Z documentation

## Testing
- [ ] All tests pass
- [ ] New tests added
- [ ] Manual testing completed

## Screenshots (if applicable)
[Add screenshots for UI changes]

## Related Issues
Closes #123
```

### Review Process

1. **Automated Checks**:
   - Linting (ESLint, Pylint)
   - Type checking (TypeScript)
   - Unit tests
   - Build verification

2. **Code Review**:
   - At least 1 approving review required
   - Address all review comments
   - Make requested changes

3. **Merge**:
   - Squash and merge (for feature branches)
   - Rebase and merge (for main)

---

## Testing Guidelines

### Backend Testing

**Run tests**:
```bash
cd backend
python manage.py test
```

**Test structure**:
```python
# app_name/tests.py
from django.test import TestCase
from accounts.models import User

class UserModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            phone_number='+919876543210',
            full_name='Test User',
            user_type='FARMER',
            password='Test123!'
        )
    
    def test_user_creation(self):
        self.assertEqual(self.user.phone_number, '+919876543210')
        self.assertFalse(self.user.is_verified)
    
    def test_user_string_representation(self):
        self.assertEqual(str(self.user), 'Test User (+919876543210)')
```

**Test Coverage**:
- Models: Test field validation, methods, relationships
- Serializers: Test validation logic
- Views: Test API endpoints with different permissions
- Business Logic: Test critical functions

### Frontend Testing

**Linting**:
```bash
cd frontend
npm run lint
```

**Type Checking**:
```bash
npm run build  # Runs TypeScript compiler
```

**Manual Testing**:
- Test all user flows (register → login → dashboard)
- Test form validation
- Test API error handling
- Test responsive design

---

## Issue Reporting

### Bug Reports

**Required Information**:
- **Environment**: OS, browser, Python/Node version
- **Steps to Reproduce**: Numbered steps
- **Expected Behavior**: What should happen
- **Actual Behavior**: What actually happens
- **Screenshots/Logs**: If applicable
- **Possible Fix**: If you have a suggestion

**Example**:
```markdown
**Environment:**
- OS: Windows 11
- Browser: Chrome 120
- Python: 3.11.5
- Django: 4.2.9

**Steps to Reproduce:**
1. Login as farmer
2. Navigate to create listing page
3. Submit form without entering variety
4. Observe error

**Expected Behavior:**
Should show validation error: "Variety is required"

**Actual Behavior:**
Form submits with 500 Internal Server Error

**Error Log:**
```
KeyError: 'variety' at serializers.py:45
```

**Possible Fix:**
Add validation in CropListingSerializer
```

### Feature Requests

**Template**:
```markdown
**Is your feature request related to a problem?**
A clear description of the problem.

**Proposed Solution**
How you envision the feature working.

**Alternatives Considered**
Other approaches you've thought about.

**Additional Context**
Any other relevant information.
```

---

## Questions?

If you have questions:

1. Check existing [documentation](./README.md)
2. Search [existing issues](https://github.com/Srimanth3272/AgriNexa/issues)
3. Check the [AI Assistant Guide](./AI_ASSISTANT_GUIDE.md)
4. Open a new issue with the `question` label

---

**Thank you for contributing to AgriNexa!** 🌾
