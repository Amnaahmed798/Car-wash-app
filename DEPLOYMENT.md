# Production Deployment Guide for Car Wash Application

## Overview
This guide provides instructions for deploying the Car Wash application in a production environment using Docker and Docker Compose.

## Prerequisites

- Docker and Docker Compose installed
- PostgreSQL database (can be deployed with the provided docker-compose)
- Domain name configured for your server
- SSL certificate (for HTTPS)

## Environment Configuration

### Backend Environment Variables

Create a `.env` file in the backend directory with the following variables:

```bash
# Database Configuration
DATABASE_URL="postgresql://username:password@your-postgres-host:5432/carwash_prod"

# Backend Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# Authentication Configuration
SECRET_KEY=your-very-long-and-secure-secret-key-here-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Admin Configuration
ADMIN_EMAIL=admin@yourdomain.com
ADMIN_PASSWORD=SecurePassword123!

# Email Configuration (for OTP verification)
SMTP_SERVER=smtp.yourprovider.com
SMTP_PORT=587
SMTP_USERNAME=your-email@yourdomain.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=your-email@yourdomain.com

# Environment
ENVIRONMENT=production
```

### Frontend Environment Variables

Create a `.env.production` file in the frontend directory with the following variables:

```bash
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NEXT_PUBLIC_GOOGLE_MAPS_API_KEY=your-production-google-maps-api-key
NEXT_PUBLIC_APP_ENV=production
```

## Docker Deployment

### Local Production Deployment

1. Navigate to the project root directory
2. Run the following command to build and start the services:

```bash
docker-compose -f docker-compose.prod.yml up --build -d
```

### Single Server Deployment

For a single server deployment with Nginx as a reverse proxy:

1. Ensure your domain points to your server IP
2. Install SSL certificates (e.g., using Let's Encrypt)
3. Update the nginx configuration in `nginx/conf.d/default.conf`
4. Run the production deployment command above

### Multi-Server Deployment

For a multi-server setup, deploy services separately:

- Database on a dedicated server/managed service
- Backend API on application servers
- Frontend on CDN or dedicated servers
- Redis for caching and session management

## Health Checks

The application provides health check endpoints:
- Backend: `GET /health` - Returns detailed health status
- Backend: `GET /metrics` - Returns system metrics
- Frontend: Standard health check

## Monitoring

Monitor the following:
- Application logs
- Database performance
- System resources (CPU, memory, disk)
- API response times
- Error rates

## Security Best Practices

- Use strong, unique passwords
- Rotate secrets regularly
- Enable HTTPS with valid certificates
- Keep dependencies updated
- Implement rate limiting
- Regular security audits

## Backup Strategy

- Regular database backups
- Application configuration backups
- SSL certificate backups
- Environment variable documentation

## Rollback Plan

1. Keep previous Docker images
2. Maintain database migration scripts
3. Document the deployment process
4. Test rollback procedures regularly

## Scaling

- Horizontal scaling: Add more backend instances
- Database: Consider read replicas
- CDN: Use for static assets
- Caching: Redis for session and data caching