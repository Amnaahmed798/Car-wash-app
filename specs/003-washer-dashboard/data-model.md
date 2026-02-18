# Data Model: Washer Dashboard

## Overview
Data models required for implementing the Washer Dashboard feature based on the specification in `/specs/003-washer-dashboard/spec.md`.

## Frontend Data Models

### Washer Dashboard State
```typescript
interface WasherDashboardState {
  bookings: Booking[];
  earnings: EarningsSummary;
  profile: WasherProfile;
  availability: AvailabilityStatus;
  isLoading: boolean;
  error: string | null;
}
```

### Booking Model
```typescript
interface Booking {
  id: string;                    // Unique booking identifier
  customerId: string;           // Reference to customer
  customerName: string;         // Customer's full name
  carDetails: string;           // Car type, model, etc.
  serviceType: string;          // Type of service requested
  vehicleType: string;          // Sedan, SUV, Hatchback, Bike
  status: BookingStatus;        // Pending, Accepted, In Progress, Completed, Cancelled
  bookingDate: string;          // Date and time of booking
  assignedAt?: string;          // When assigned to washer
  acceptedAt?: string;          // When accepted by washer
  completedAt?: string;         // When completed
  totalAmount: number;          // Total booking amount
  createdAt: string;            // Creation timestamp
  updatedAt: string;            // Last update timestamp
}
```

### Booking Status Enum
```typescript
enum BookingStatus {
  PENDING = "PENDING",           // Awaiting washer assignment
  ACCEPTED = "ACCEPTED",         // Washer accepted the booking
  IN_PROGRESS = "IN_PROGRESS",   // Service in progress
  COMPLETED = "COMPLETED",       // Service completed
  CANCELLED = "CANCELLED"        // Booking cancelled
}
```

### Earnings Summary Model
```typescript
interface EarningsSummary {
  lifetimeEarnings: number;      // Total earnings over lifetime
  currentMonthEarnings: number;  // Earnings in current month
  pendingEarnings: number;       // Completed but not paid
  receivedEarnings: number;      // Already received payments
  currency: string;              // Currency code (e.g., SAR)
}
```

### Earnings Breakdown Model
```typescript
interface EarningsBreakdown {
  monthYear: string;             // Format: "January 2026"
  totalEarnings: number;         // Total for the month
  amountReceived: number;        // Amount already received
  amountPending: number;         // Amount pending
  paymentStatus: PaymentStatus;  // PAID, PARTIALLY_PAID, PENDING
}
```

### Payment Status Enum
```typescript
enum PaymentStatus {
  PAID = "PAID",
  PARTIALLY_PAID = "PARTIALLY_PAID",
  PENDING = "PENDING"
}
```

### Individual Earning Entry
```typescript
interface EarningEntry {
  bookingId: string;             // Associated booking ID
  serviceName: string;           // Service performed
  completionDate: string;        // When service was completed
  amountEarned: number;          // Amount earned from this booking
  paymentStatus: PaymentStatus;  // Current payment status
  paymentDate?: string;          // When payment was received
}
```

### Washer Profile Model
```typescript
interface WasherProfile {
  id: string;                    // Washer unique ID
  fullName: string;              // Washer's full name
  email: string;                 // Email address
  phoneNumber: string;           // Contact number
  profilePicture?: string;       // Optional profile picture URL
  vehicleDetails: VehicleDetails;// Vehicle and equipment details
  serviceArea: string;           // Area where washer operates
  createdAt: string;             // Account creation date
  updatedAt: string;             // Last profile update
}
```

### Vehicle Details Model
```typescript
interface VehicleDetails {
  vehicleType: string;           // Car, van, truck, etc.
  vehicleModel: string;          // Model and year
  equipment: string[];           // Equipment list
  licensePlate: string;          // Vehicle license plate
}
```

### Availability Status Model
```typescript
interface AvailabilityStatus {
  isOnline: boolean;             // Whether washer is accepting bookings
  lastUpdated: string;           // When status was last changed
  reason?: string;               // Optional reason for offline status
}
```

## Backend Data Models

### Washer API Response Models
```python
class WasherDashboardResponse(SQLModel):
    total_bookings: int
    active_bookings: int
    completed_bookings: int
    lifetime_earnings: float
    pending_bookings_count: int
    pending_earnings_amount: float
    availability_status: str
    bookings: List[BookingRead]
    earnings_summary: EarningsSummaryRead

class BookingRead(SQLModel):
    id: uuid.UUID
    customer_id: uuid.UUID
    customer_name: str
    car_details: str
    service_type: str
    vehicle_type: str
    status: BookingStatus
    booking_date: datetime
    assigned_at: Optional[datetime] = None
    accepted_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    total_amount: float
    created_at: datetime
    updated_at: datetime

class EarningsSummaryRead(SQLModel):
    lifetime_earnings: float
    current_month_earnings: float
    pending_earnings: float
    received_earnings: float
    currency: str = "SAR"
```

### Backend Request Models
```python
class UpdateBookingStatusRequest(SQLModel):
    status: BookingStatus

class UpdateAvailabilityRequest(SQLModel):
    is_online: bool
    reason: Optional[str] = None

class UpdateWasherProfileRequest(SQLModel):
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    vehicle_details: Optional[dict] = None
    service_area: Optional[str] = None
```

## Validation Rules

### Booking Validation
- Status transitions must follow logical sequence: PENDING → ACCEPTED → IN_PROGRESS → COMPLETED
- Booking date must be in the future for new bookings
- Customer and washer details must be valid before status updates
- Total amount must be positive

### Earnings Validation
- Earnings amounts must be non-negative
- Payment status must align with payment dates
- Monthly earnings must aggregate individual booking earnings

### Profile Validation
- Email must be in valid format
- Phone number must follow international format
- Service area must be within operational boundaries

## State Transitions

### Booking State Transitions
```
PENDING → ACCEPTED → IN_PROGRESS → COMPLETED
PENDING → CANCELLED
ACCEPTED → CANCELLED
IN_PROGRESS → COMPLETED
IN_PROGRESS → CANCELLED
```

### Earnings State Transitions
```
PENDING (after booking completion) → RECEIVED (after payment processing)
```

### Availability State Transitions
```
OFFLINE → ONLINE
ONLINE → OFFLINE
```

## Relationships
- One Washer can have many Bookings (as service provider)
- One Booking belongs to one Washer
- One Booking contributes to Earnings
- Earnings are grouped by Month/Year
- Profile belongs to one Washer