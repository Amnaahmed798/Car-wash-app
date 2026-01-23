# Quickstart Guide: Frontend and Backend Setup

## Prerequisites

- Python 3.12+
- Node.js 18+
- npm/yarn package manager
- NeonDB account and connection string

## Setup Instructions

### Backend Setup (FastAPI)

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment and install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your NeonDB connection string and JWT secret
   ```

4. **Start the backend server**
   ```bash
   uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
   ```

5. **Verify backend is running**
   - Visit http://localhost:8000/health
   - Should return: `{"status": "healthy", "timestamp": "...", "version": "1.0.0"}`

### Frontend Setup (Next.js)

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env.local
   # Edit .env.local with your backend API URL
   ```

4. **Start the frontend server**
   ```bash
   npm run dev
   # or
   yarn dev
   ```

5. **Access the application**
   - Visit http://localhost:3000
   - The frontend should connect to the backend API at http://localhost:8000

## Troubleshooting Connection Issues

### Common Problems and Solutions

1. **CORS Error**
   - Ensure backend CORS settings allow frontend origin
   - Check backend `config/settings.py` for `ALLOWED_ORIGINS`

2. **Database Connection Error**
   - Verify NeonDB connection string in backend `.env`
   - Ensure NeonDB is accessible from your environment

3. **JWT Authentication Issues**
   - Check that JWT secret is identical in frontend and backend
   - Verify token expiration and refresh mechanisms

4. **Port Conflicts**
   - Ensure ports 8000 (backend) and 3000 (frontend) are available
   - Modify ports in configuration if necessary

## API Endpoints

- **Health Check**: `GET /health`
- **Authentication**: `POST /auth/login`, `POST /auth/logout`
- **Protected Routes**: Require JWT token in Authorization header

## Environment Variables

### Backend (.env)
```
DATABASE_URL=your_neondb_connection_string
JWT_SECRET=your_jwt_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
CORS_ORIGINS=["http://localhost:3000"]
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_JWT_STORAGE_KEY=carwash-jwt-token
```

## Verification Steps

1. Both servers start without errors
2. Frontend successfully fetches data from backend
3. Authentication flow works (login, protected routes, logout)
4. Health check endpoint returns healthy status