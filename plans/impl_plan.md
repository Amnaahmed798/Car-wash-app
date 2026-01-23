# Implementation Plan: Car Washing Service Platform

## Feature Specification
**File**: specs/car-wash-platform/spec.md
**Branch**: feature-car-wash-platform-auth

## Technical Context

### Backend Architecture
- **Framework**: FastAPI (already implemented in current backend)
- **ORM**: SQLModel with PostgreSQL (already implemented)
- **Authentication**: Better Auth library
- **Database**: PostgreSQL (Neon-ready)
- **Email Service**: SMTP or email provider (Postmark, SendGrid, etc.)

### Frontend Architecture
- **Customer App**: Web/Mobile
- **Washer App**: Web/Mobile
- **Admin Panel**: Web Dashboard

### Current State
- [X] SQLModel ORM with PostgreSQL connection established
- [X] Basic service and pricing models created
- [X] API endpoints for services and pricing functional
- [ ] User authentication system (NEEDS IMPLEMENTATION)
- [ ] Better Auth integration (NEEDS IMPLEMENTATION)
- [ ] Email verification system (NEEDS IMPLEMENTATION)
- [ ] Role-based access control (NEEDS IMPLEMENTATION)

### Dependencies
- **Better Auth**: Authentication library (selected)
- **SQLModel**: ORM for PostgreSQL
- **PostgreSQL**: Database
- **Email Service**: For OTP/verification emails
- **FastAPI**: Web framework (already in use)

### Integration Points
- [ ] Better Auth with FastAPI
- [ ] Email service with user registration/verification
- [ ] Database with user management
- [ ] Frontend authentication flows

## Constitution Check

### Compliance Status
- [ ] Data Privacy: User data handling per requirements
- [ ] Authentication: Email verification enforced
- [ ] Authorization: Role-based access control
- [ ] Security: Secure password handling
- [ ] Audit: User action logging

### Gate Requirements
- [ ] Authentication system must support email verification
- [ ] Role-based access must be enforced
- [ ] Email verification workflow must be secure
- [ ] User data must be properly validated

## Phase 0: Research & Discovery

### Research Tasks

#### 1. Better Auth Integration
**Task**: Research Better Auth integration with FastAPI
**Decision**: Choose between Better Auth libraries or custom implementation
**Rationale**: Need to select appropriate authentication library
**Alternatives**:
- Better Auth (official library)
- Auth0 integration
- Custom JWT implementation
- OAuth2 with FastAPI Security

#### 2. Email Service Provider
**Task**: Research email service providers for OTP delivery
**Decision**: Select email service provider
**Rationale**: Need reliable OTP delivery
**Alternatives**:
- SMTP with Gmail/other provider
- Postmark
- SendGrid
- AWS SES
- Resend (Resend.com)

#### 3. User Role Management
**Task**: Research role-based access control patterns
**Decision**: Implement RBAC system
**Rationale**: Different user types need different permissions
**Alternatives**:
- JWT claims-based
- Database-based roles
- Policy-based access control

## Phase 1: Data Model Design

### User Entity
```
User
├── id: UUID
├── email: String (unique, verified)
├── full_name: String
├── password_hash: String
├── role: Enum (CUSTOMER, WASHER, ADMIN)
├── status: Enum (PENDING, ACTIVE, BLOCKED, PENDING_APPROVAL, APPROVED, REJECTED)
├── phone_number: String (E.164 format, optional)
├── cnic_id: String (for washers, optional)
├── service_area: String (for washers, optional)
├── vehicle_details: JSON (for washers, optional)
├── email_verified: Boolean
├── created_at: DateTime
├── updated_at: DateTime
└── last_login: DateTime
```

### Booking Entity
```
Booking
├── id: UUID
├── customer_id: UUID (FK to User)
├── washer_id: UUID (FK to User, nullable until assigned)
├── service_type: String
├── vehicle_type: Enum (sedan, suv, hatchback, bike)
├── status: Enum (PENDING, ASSIGNED, ACCEPTED, IN_PROGRESS, COMPLETED, CANCELLED)
├── booking_date: DateTime
├── assigned_at: DateTime (nullable)
├── accepted_at: DateTime (nullable)
├── completed_at: DateTime (nullable)
├── total_amount: Decimal
└── created_at: DateTime
```

### Verification Entity
```
Verification
├── id: UUID
├── user_id: UUID (FK to User)
├── verification_type: Enum (EMAIL, PHONE)
├── verification_code: String (6-digit OTP)
├── expires_at: DateTime
├── attempts: Integer
├── verified_at: DateTime (nullable)
└── created_at: DateTime
```

## Phase 2: API Contracts

### Authentication Endpoints

#### Customer Registration
```
POST /api/v1/auth/customer/register
Request:
{
  "full_name": "string",
  "email": "email",
  "password": "string",
  "accept_terms": "boolean"
}

Response:
{
  "status": "success",
  "message": "Verification email sent",
  "user_id": "uuid"
}
```

#### Customer Login
```
POST /api/v1/auth/customer/login
Request:
{
  "email": "email",
  "password": "string"
}

Response:
{
  "status": "success",
  "access_token": "jwt_token",
  "refresh_token": "jwt_token",
  "user": {
    "id": "uuid",
    "email": "email",
    "full_name": "string",
    "role": "CUSTOMER"
  }
}
```

#### Email Verification
```
POST /api/v1/auth/verify-email
Request:
{
  "user_id": "uuid",
  "verification_code": "6-digit string"
}

Response:
{
  "status": "success",
  "message": "Email verified successfully"
}
```

#### Washer Registration
```
POST /api/v1/auth/washer/register
Request:
{
  "full_name": "string",
  "email": "email",
  "password": "string",
  "cnic_id": "string",
  "service_area": "string",
  "vehicle_details": "object (optional)",
  "accept_terms": "boolean"
}

Response:
{
  "status": "success",
  "message": "Account created. Awaiting admin approval.",
  "user_id": "uuid"
}
```

#### Admin Approval
```
POST /api/v1/admin/washers/{washer_id}/approve
Request:
{
  "approved": "boolean",
  "reason": "string (optional)"
}

Response:
{
  "status": "success",
  "message": "Washer status updated"
}
```

## Phase 3: Implementation Plan

### Sprint 1: Authentication Setup
- [ ] Integrate Better Auth with FastAPI
- [ ] Create User model with role-based status
- [ ] Implement email verification system
- [ ] Set up email service integration

### Sprint 2: User Registration & Login
- [ ] Customer registration flow
- [ ] Customer login flow
- [ ] Washer registration flow
- [ ] Washer login with approval check

### Sprint 3: Admin Panel
- [ ] Admin authentication
- [ ] Washer management interface
- [ ] User management interface
- [ ] Approval/rejection workflows

### Sprint 4: Booking System
- [ ] Booking creation (customer)
- [ ] Booking assignment (admin/washer)
- [ ] Job status updates (washer)
- [ ] Booking management interface

## Phase 4: Security Considerations

### Authentication Security
- [ ] Password hashing with bcrypt
- [ ] JWT token security
- [ ] Rate limiting on auth endpoints
- [ ] Secure session management

### Data Protection
- [ ] Email verification enforcement
- [ ] Role-based access control
- [ ] Input validation and sanitization
- [ ] Audit logging for sensitive actions

## Phase 5: Testing Strategy

### Unit Tests
- [ ] Authentication service tests
- [ ] User model validation tests
- [ ] Email verification flow tests
- [ ] Role-based access tests

### Integration Tests
- [ ] End-to-end registration flow
- [ ] Login and session management
- [ ] Admin approval workflow
- [ ] Booking system integration

## Phase 6: Deployment

### Environment Setup
- [ ] PostgreSQL database configuration
- [ ] Email service configuration
- [ ] Environment variables setup
- [ ] SSL/HTTPS configuration

### Production Considerations
- [ ] Load balancing
- [ ] Database connection pooling
- [ ] Caching strategy
- [ ] Monitoring and logging