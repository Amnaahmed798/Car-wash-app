# Data Model: Frontend and Backend Setup

## Primary Entities

### Connection Configuration
**Description**: Parameters defining how frontend communicates with backend
- **api_url**: String - Base URL for backend API (e.g., "http://localhost:8000")
- **headers**: Object - Default headers for API requests
- **auth_token**: String (optional) - JWT token for authentication
- **timeout**: Integer - Request timeout in milliseconds

### API Endpoint
**Description**: Defined interfaces for communication between frontend and backend services
- **path**: String - API endpoint path (e.g., "/api/auth/login")
- **method**: Enum (GET, POST, PUT, DELETE) - HTTP method
- **requires_auth**: Boolean - Whether authentication is required
- **response_schema**: Object - Expected response structure

## Database Schema (NeonDB/PostgreSQL)

### User Session Table
- **id**: UUID (primary key)
- **jwt_token**: VARCHAR(512) - JWT token string
- **expires_at**: TIMESTAMP - Token expiration time
- **created_at**: TIMESTAMP - Session creation time
- **user_id**: UUID - Associated user identifier

### Health Check Response
- **status**: Enum (healthy, degraded, unavailable) - Overall system status
- **timestamp**: TIMESTAMP - Check execution time
- **services**: JSON - Individual service statuses
- **version**: VARCHAR(32) - Application version

## Configuration Models

### Backend Settings
- **database_url**: String - NeonDB connection string
- **jwt_secret**: String - Secret for JWT signing
- **cors_origins**: Array[String] - Allowed origins for CORS
- **port**: Integer - Port to listen on (default: 8000)

### Frontend Settings
- **api_base_url**: String - Backend API base URL
- **port**: Integer - Port to serve frontend (default: 3000)
- **environment**: Enum (development, production, test) - Runtime environment