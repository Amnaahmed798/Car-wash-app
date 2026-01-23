# Quickstart Guide: Car Washing Service Platform

## Prerequisites

### System Requirements
- Python 3.9+
- PostgreSQL 12+
- Node.js 16+ (for frontend)
- Git

### Environment Setup
1. Clone the repository
   ```bash
   git clone <repository-url>
   cd car-wash-service
   ```

2. Create virtual environment
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install backend dependencies
   ```bash
   pip install -r backend/requirements.txt
   ```

4. Install frontend dependencies
   ```bash
   cd frontend
   npm install
   cd ..
   ```

## Database Setup

### PostgreSQL Configuration
1. Install PostgreSQL and create database:
   ```sql
   CREATE DATABASE car_wash_service;
   CREATE USER car_wash_user WITH PASSWORD 'secure_password';
   GRANT ALL PRIVILEGES ON DATABASE car_wash_service TO car_wash_user;
   ```

2. Set environment variables in `backend/.env`:
   ```env
   DATABASE_URL=postgresql://car_wash_user:secure_password@localhost:5432/car_wash_service
   SECRET_KEY=your-super-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   REFRESH_TOKEN_EXPIRE_DAYS=7
   RESEND_API_KEY=your-resend-api-key
   ```

### Run Database Migrations
```bash
cd backend
python -m alembic upgrade head
```

## Running the Application

### Backend (FastAPI)
```bash
cd backend
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend will be available at: `http://localhost:8000`

### Frontend (Next.js)
```bash
cd frontend
npm run dev
```

Frontend will be available at: `http://localhost:3000`

## API Documentation
- Interactive API docs: `http://localhost:8000/docs`
- Alternative API docs: `http://localhost:8000/redoc`

## Authentication Setup

### Lucia Auth Configuration
The system uses Lucia Auth for session management. The following environment variables are required:

- `SECRET_KEY`: Secret key for JWT signing
- `ALGORITHM`: JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiration (default: 30)
- `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token expiration (default: 7)

### Email Service (Resend)
- `RESEND_API_KEY`: Your Resend API key
- `EMAIL_FROM`: Default sender email address

## Initial Setup

### Create Admin User
```bash
cd backend
python scripts/create_admin.py --email admin@example.com --password admin123 --name "Admin User"
```

### Seed Initial Data
```bash
python scripts/seed_data.py
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Deployment

### Production Environment
1. Set production environment variables:
   ```env
   ENVIRONMENT=production
   DATABASE_URL=postgresql://...
   SECRET_KEY=...
   ```

2. Build frontend for production:
   ```bash
   cd frontend
   npm run build
   ```

3. Run backend with production settings:
   ```bash
   cd backend
   gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

## Troubleshooting

### Common Issues
1. **Database Connection**: Ensure PostgreSQL is running and credentials are correct
2. **Port Conflicts**: Check if ports 8000 or 3000 are already in use
3. **Dependency Issues**: Run `pip install -r requirements.txt` again if imports fail

### Environment Variables
Make sure all required environment variables are set before running the application.

## Development Workflow

### Adding New Features
1. Create a new branch: `git checkout -b feature/new-feature-name`
2. Update data models in `src/models/`
3. Create API endpoints in `src/api/`
4. Write tests in `tests/`
5. Update documentation
6. Submit pull request

### Database Changes
1. Create migration: `alembic revision --autogenerate -m "Description of change"`
2. Update migration file if needed
3. Run migration: `alembic upgrade head`