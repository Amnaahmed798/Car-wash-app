# Quickstart Guide: Washer Dashboard

## Overview
This guide provides a quick introduction to developing the Washer Dashboard feature based on the specification in `/specs/003-washer-dashboard/spec.md`.

## Prerequisites
- Node.js 18.x or higher
- Python 3.12
- PostgreSQL database (NeonDB)
- Git
- npm or yarn

## Setup Instructions

### 1. Clone and Navigate to Project
```bash
git clone <repository-url>
cd <project-root>
```

### 2. Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your database connection details

# Run database migrations
python -m alembic upgrade head

# Start backend server
python -m uvicorn src.main:app --reload
```

### 3. Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.local.example .env.local
# Edit .env.local with your API URL

# Start frontend development server
npm run dev
```

## Key Components to Implement

### 1. Washer Dashboard Layout (`frontend/app/washer/layout.tsx`)
- Create a layout with sidebar navigation
- Implement hamburger menu for mobile responsiveness
- Add protected route logic to ensure only washers can access

### 2. Dashboard Overview Page (`frontend/app/washer/page.tsx`)
- Display summary cards for total bookings, active bookings, completed bookings
- Show lifetime earnings
- Implement availability toggle
- Display quick indicators for pending bookings and earnings

### 3. Bookings Page (`frontend/app/washer/bookings/page.tsx`)
- Create persistent booking list that doesn't disappear
- Implement filtering by booking status
- Add action buttons for accept/reject, start, complete
- Show booking details: ID, customer name, car details, service type, date/time

### 4. Earnings Page (`frontend/app/washer/earnings/page.tsx`)
- Display earnings overview cards
- Implement date range filters (daily, weekly, monthly)
- Create monthly salary view with payment status badges
- Show expandable booking-level earnings breakdown

### 5. Profile Page (`frontend/app/washer/profile/page.tsx`)
- Display washer profile information
- Implement profile editing functionality
- Add availability toggle controls

## API Endpoints to Develop

### Backend: `backend/src/api/v1/washer.py`
```python
# Dashboard overview
@app.get("/washer/dashboard")
async def get_washer_dashboard(washer: Washer = Depends(get_current_washer)):
    pass

# Bookings management
@app.get("/washer/bookings")
async def get_washer_bookings(washer: Washer = Depends(get_current_washer)):
    pass

@app.put("/washer/bookings/{booking_id}/status")
async def update_booking_status(booking_id: str, request: UpdateStatusRequest, washer: Washer = Depends(get_current_washer)):
    pass

# Earnings
@app.get("/washer/earnings")
async def get_washer_earnings(washer: Washer = Depends(get_current_washer)):
    pass

# Profile
@app.get("/washer/profile")
async def get_washer_profile(washer: Washer = Depends(get_current_washer)):
    pass

@app.put("/washer/profile")
async def update_washer_profile(request: UpdateProfileRequest, washer: Washer = Depends(get_current_washer)):
    pass
```

## Testing Strategy

### Frontend Tests
```bash
# Run frontend tests
npm test

# Test specific washer components
npm test -- --testPathPattern=washer
```

### Backend Tests
```bash
# Run backend tests
pytest tests/

# Test washer-specific functionality
pytest tests/test_washer_api.py
```

## Environment Variables

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL="http://localhost:8000/api/v1"
NEXT_PUBLIC_API_BASE_URL="http://localhost:8000"
```

### Backend (.env)
```
DATABASE_URL="postgresql://user:password@localhost:5432/washer_app"
JWT_SECRET="your-secret-key"
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Common Commands

### Development
```bash
# Start both servers in development mode
# Backend: python -m uvicorn src.main:app --reload
# Frontend: npm run dev
```

### Building for Production
```bash
# Frontend
cd frontend
npm run build

# Backend (if needed)
cd backend
# Build and deploy with your preferred method
```

### Database Operations
```bash
# Run migrations
cd backend
python -m alembic upgrade head

# Create new migration
python -m alembic revision --autogenerate -m "washer dashboard models"
```

## Troubleshooting

### Common Issues
1. **Washer authentication fails**: Ensure JWT tokens are properly configured
2. **Sidebar not responsive**: Check mobile breakpoint settings in Tailwind CSS
3. **Real-time updates not working**: Verify polling intervals and API response times
4. **Earnings not calculating correctly**: Check backend aggregation logic

### Debugging Tips
- Enable detailed logging in both frontend and backend
- Use browser developer tools to inspect API requests
- Check database connections and permissions
- Verify environment variable configurations

## Next Steps
1. Implement the washer dashboard layout with sidebar
2. Create the dashboard overview page with summary cards
3. Develop the persistent bookings list functionality
4. Build the earnings tracking system
5. Add profile management features
6. Write comprehensive tests
7. Perform integration testing