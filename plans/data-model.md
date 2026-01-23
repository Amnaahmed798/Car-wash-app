# Data Model: Car Washing Service Platform

## User Entity

### Fields
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | Primary Key, Not Null | Unique identifier for user |
| email | String(255) | Unique, Not Null | User's email address |
| full_name | String(255) | Not Null | User's full name |
| password_hash | String(255) | Not Null | Hashed password |
| role | Enum | Not Null | User role (CUSTOMER, WASHER, ADMIN) |
| status | Enum | Not Null | Account status |
| email_verified | Boolean | Default: False | Whether email is verified |
| phone_number | String(20) | Optional | E.164 format phone number |
| cnic_id | String(50) | Optional | CNIC/ID for washers |
| service_area | String(100) | Optional | Service area for washers |
| vehicle_details | JSON | Optional | Washer vehicle details |
| created_at | DateTime | Default: Now | Account creation timestamp |
| updated_at | DateTime | Auto-update | Last update timestamp |
| last_login | DateTime | Optional | Last login timestamp |

### Validations
- Email format validation
- Password strength: minimum 8 characters
- Unique email constraint
- Role enum values: CUSTOMER, WASHER, ADMIN
- Status enum values:
  - CUSTOMER: ACTIVE, BLOCKED
  - WASHER: PENDING_APPROVAL, APPROVED, REJECTED, SUSPENDED
  - ADMIN: ACTIVE

### Relationships
- One-to-many: User → Booking (as customer)
- One-to-many: User → Booking (as washer)
- One-to-many: User → Verification

## Booking Entity

### Fields
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | Primary Key, Not Null | Unique identifier for booking |
| customer_id | UUID | Foreign Key, Not Null | Customer who made booking |
| washer_id | UUID | Foreign Key, Nullable | Washer assigned to booking |
| service_type | String(100) | Not Null | Type of service |
| vehicle_type | Enum | Not Null | Vehicle type (sedan, suv, hatchback, bike) |
| status | Enum | Not Null | Booking status |
| booking_date | DateTime | Not Null | Date/time of booking |
| assigned_at | DateTime | Nullable | When washer was assigned |
| accepted_at | DateTime | Nullable | When washer accepted |
| completed_at | DateTime | Nullable | When job was completed |
| total_amount | Decimal(10,2) | Not Null | Total amount for booking |
| created_at | DateTime | Default: Now | Booking creation timestamp |
| updated_at | DateTime | Auto-update | Last update timestamp |

### Validations
- Vehicle type enum: sedan, suv, hatchback, bike
- Status enum: PENDING, ASSIGNED, ACCEPTED, IN_PROGRESS, COMPLETED, CANCELLED
- Positive total_amount
- booking_date in future

### Relationships
- Many-to-one: Booking → User (customer)
- Many-to-one: Booking → User (washer, optional)

## Verification Entity

### Fields
| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | Primary Key, Not Null | Unique identifier for verification |
| user_id | UUID | Foreign Key, Not Null | User being verified |
| verification_type | Enum | Not Null | Type of verification (EMAIL, PHONE) |
| verification_code | String(10) | Not Null | 6-digit OTP code |
| expires_at | DateTime | Not Null | When code expires |
| attempts | Integer | Default: 0 | Number of attempts |
| verified_at | DateTime | Nullable | When verified |
| created_at | DateTime | Default: Now | Verification creation timestamp |

### Validations
- verification_type enum: EMAIL, PHONE
- verification_code format: 6 digits
- expires_at: 10 minutes after creation
- Maximum 3 attempts

### Relationships
- Many-to-one: Verification → User

## Database Indexes

### User Table
- `idx_users_email` (email) - For login lookups
- `idx_users_role` (role) - For role-based queries
- `idx_users_status` (status) - For status filtering

### Booking Table
- `idx_bookings_customer_id` (customer_id) - For customer bookings
- `idx_bookings_washer_id` (washer_id) - For washer assignments
- `idx_bookings_status` (status) - For status filtering
- `idx_bookings_date` (booking_date) - For date-based queries

### Verification Table
- `idx_verification_user_id` (user_id) - For user verification lookups
- `idx_verification_code` (verification_code) - For verification lookups
- `idx_verification_expires_at` (expires_at) - For expired code cleanup

## State Transitions

### Booking Status Transitions
```
PENDING → ASSIGNED → ACCEPTED → IN_PROGRESS → COMPLETED
PENDING → CANCELLED
ASSIGNED → CANCELLED (if rejected)
```

### Washer Account Status Transitions
```
PENDING_APPROVAL → APPROVED
PENDING_APPROVAL → REJECTED
APPROVED → SUSPENDED
SUSPENDED → APPROVED
```

## Data Integrity Rules

### User Constraints
- Email uniqueness enforced at database level
- Password must be hashed before storage
- Role and status enums enforced at database level

### Booking Constraints
- Customer and washer must be different users
- Cannot assign washer to past booking
- Status transitions validated in application layer

### Verification Constraints
- Only one active verification per user/type
- Expired codes cannot be used
- Attempts counter prevents brute force