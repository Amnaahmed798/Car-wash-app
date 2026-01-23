# Research: Car Washing Service Platform

## Better Auth Integration Research

### Decision: Use Better Auth library for authentication
**Rationale**: Better Auth is a modern authentication library that provides secure authentication with good database integration. It supports various authentication methods and works well with FastAPI and PostgreSQL. It provides built-in session management and follows security best practices.

**Alternatives considered**:
1. **Better Auth**: Modern, well-documented, good FastAPI integration, built-in security features
2. **Auth0**: Third-party service, easier but less control and potential costs
3. **Custom JWT**: More control but more security considerations and maintenance
4. **OAuth2 with FastAPI Security**: Built-in but requires more setup and security management

**Chosen**: Better Auth with PostgreSQL adapter

### Implementation Approach
- Use Better Auth with PostgreSQL database adapter
- Implement session-based authentication
- Store user sessions in database for security
- Use secure password hashing with passlib
- Support email-based authentication with OTP verification

## Email Service Provider Research

### Decision: Use free SMTP (Gmail) for MVP email OTP delivery
**Rationale**: Free SMTP with Gmail provides a cost-effective solution for MVP development. It's simple to set up and sufficient for initial user verification needs. For production, we can migrate to more robust solutions like Resend, Postmark, or AWS SES.

**Alternatives considered**:
1. **Free SMTP (Gmail)**: Cost-effective for MVP, simple setup
2. **Resend**: Modern, developer-friendly, good Python support
3. **Postmark**: Reliable but more expensive
4. **SendGrid**: Feature-rich but complex setup
5. **AWS SES**: Cost-effective but requires domain setup

**Chosen**: Free SMTP with Gmail for MVP, with migration path to paid service for production

## Role-Based Access Control Research

### Decision: Database-based roles with JWT claims
**Rationale**: Combines the flexibility of database-based roles with the efficiency of JWT claims. Roles can be updated in real-time while maintaining performance. This approach allows for dynamic role changes without requiring token refreshes.

**Implementation**:
- Store roles in User table as enum
- Include role in JWT token for fast access
- Validate permissions on sensitive endpoints
- Use middleware for role-based access control

**Alternatives considered**:
1. **JWT Claims Only**: Fast but requires token refresh on role changes
2. **Database Lookups**: Flexible but slower performance
3. **Policy-Based**: Complex but very flexible
4. **Hybrid Approach**: Combines database and JWT (selected)

## User Entity Design Research

### Decision: Single User table with role-based status
**Rationale**: Simpler than separate tables per user type. Easier to manage relationships and permissions. Common pattern in multi-tenant applications. Supports the three required user types (Customer, Washer, Admin) with different permissions.

**Fields Determined**:
- id: UUID (primary key)
- email: String (unique, indexed)
- full_name: String
- password_hash: String (hashed with bcrypt)
- role: Enum (CUSTOMER, WASHER, ADMIN)
- status: Enum (ACTIVE, BLOCKED, PENDING_APPROVAL, APPROVED, REJECTED, SUSPENDED)
- email_verified: Boolean (default: false)
- created_at: DateTime (default: now)
- updated_at: DateTime (auto-update)
- last_login: DateTime (nullable)

## Verification System Research

### Decision: Separate Verification table with OTP codes
**Rationale**: Separates concerns between user data and verification process. Allows for multiple verification types (email, phone in future) and proper expiration/attempt tracking. Supports the email verification requirement with OTP codes.

**Implementation**:
- Verification table with user_id foreign key
- OTP codes with 6-digit format
- 10-minute expiration
- Maximum 3 attempts
- Track verification attempts and status

## Booking System Research

### Decision: Flexible booking model with status transitions
**Rationale**: Supports the complete workflow from booking to completion. Allows for different status transitions based on user roles. Enables real-time tracking of job progress through the required states.

**Status Transitions**:
- PENDING → ASSIGNED → ACCEPTED → IN_PROGRESS → COMPLETED
- PENDING → CANCELLED
- ASSIGNED → CANCELLED (if rejected by washer)
- IN_PROGRESS → COMPLETED

## Session Management Research

### Decision: Database-based session management with JWT tokens
**Rationale**: Combines the security of database session tracking with the efficiency of JWT tokens. Allows for session revocation and real-time session management while maintaining good performance. Supports the requirement for secure authentication.

**Implementation**:
- Store session information in database
- Use JWT tokens for stateless authentication
- Implement token refresh mechanism
- Support session revocation for security

## Frontend Authentication Integration

### Decision: Next.js integration with Better Auth
**Rationale**: Better Auth provides good integration with Next.js through middleware and server components. This allows for proper authentication state management on both server and client sides, supporting the required role-based access control.

**Implementation**:
- Use Better Auth Next.js integration
- Implement middleware for route protection
- Support server-side rendering with authentication context
- Handle authentication state in client components