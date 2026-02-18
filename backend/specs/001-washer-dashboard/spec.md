# Washer Dashboard Specification

## 1. Feature Overview

### Purpose
The current washer dashboard experience is not appropriate for a real-world application. Bookings temporarily appear and disappear once a washer joins, causing confusion, loss of trust, and poor usability. This specification defines a production-grade Washer Dashboard with persistent visibility, clear earnings tracking, and structured navigation.

### Objective
Design and implement a professional washer system that provides persistent visibility, clear earnings tracking, and structured navigation, similar to real gig-worker dashboards (Uber, Careem, DoorDash).

## 2. User Stories

### Primary User: Washer
- As a washer, I want to see all my bookings persistently without them disappearing when I join
- As a washer, I want to track my earnings transparently with salary-style reporting
- As a washer, I want easy access to profile and availability management
- As a washer, I want intuitive navigation with a collapsible sidebar
- As a washer, I want to see my income in a structured, professional manner

## 3. Functional Requirements

### 3.1 Global Layout & Navigation
- **REQ-GLOB-001**: Implement collapsible sidebar navigation with hamburger menu
- **REQ-GLOB-002**: Sidebar must be accessible on all washer dashboard pages
- **REQ-GLOB-003**: Responsive behavior for mobile and tablet devices
- **REQ-GLOB-004**: Sidebar must contain: Dashboard Overview, My Bookings, Earnings, Profile, Logout
- **REQ-GLOB-005**: Hamburger icon must be visible on all screensizes

### 3.2 Dashboard Overview
- **REQ-DASH-001**: Display summary cards showing Total Bookings, Active Bookings, Completed Bookings
- **REQ-DASH-002**: Display Total Earnings (Lifetime) in prominent position
- **REQ-DASH-003**: Implement availability toggle with Online/Offline status
- **REQ-DASH-004**: Show quick indicators for pending bookings count and pending earnings amount
- **REQ-DASH-005**: Display current washer status and availability

### 3.3 My Bookings Feature
- **REQ-BOOK-001**: Bookings must never disappear from the view when washer joins
- **REQ-BOOK-002**: Support booking states: Pending, Accepted, In Progress, Completed, Cancelled
- **REQ-BOOK-003**: Each booking card must display: Booking ID, Customer name, Car details, Service type, Date & time, Status badge
- **REQ-BOOK-004**: Provide action buttons: Accept/Reject booking, Start service, Mark as completed
- **REQ-BOOK-005**: Bookings remain visible across all states
- **REQ-BOOK-006**: Status updates must not remove bookings from the list
- **REQ-BOOK-007**: Bookings must persist across reloads and sessions
- **REQ-BOOK-008**: Implement filtering by booking status

### 3.4 Earnings Section
- **REQ-EARN-001**: Display earnings overview cards: Total Earnings (Lifetime), Current Month Earnings, Pending Earnings, Received/Paid Earnings
- **REQ-EARN-002**: Implement earnings breakdown filters: Daily, Weekly, Monthly
- **REQ-EARN-003**: Create monthly salary view showing Month & Year, Total earnings, Amount Received, Amount Pending
- **REQ-EARN-004**: Display payment status badges: Paid, Partially Paid, Pending
- **REQ-EARN-005**: Create expandable booking-level earnings showing Booking ID, Service performed, Completion date, Amount earned, Payment status
- **REQ-EARN-006**: Completed booking moves earnings to Pending status
- **REQ-EARN-007**: Payment processed moves earnings to Received status
- **REQ-EARN-008**: Earnings data must never be deleted
- **REQ-EARN-009**: Maintain full financial history

### 3.5 Profile Management
- **REQ-PROF-001**: Display washer profile including: Full name, Email, Phone number
- **REQ-PROF-002**: Support optional profile picture
- **REQ-PROF-003**: Show vehicle & service details
- **REQ-PROF-004**: Provide controls to edit profile details
- **REQ-PROF-005**: Implement availability toggle (Online/Offline)

## 4. Non-Functional Requirements

### 4.1 User Experience
- **REQ-UX-001**: No disappearing data during user interaction
- **REQ-UX-002**: Clear status labels visible everywhere
- **REQ-UX-003**: Immediate feedback on all user actions
- **REQ-UX-004**: Mobile-friendly sidebar behavior
- **REQ-UX-005**: Predictable, trust-building UI
- **REQ-UX-006**: Interface must resemble real gig-worker dashboards

### 4.2 Performance
- **REQ-PERF-001**: Dashboard loads within 3 seconds
- **REQ-PERF-002**: Booking status updates reflect immediately
- **REQ-PERF-003**: Earnings data updates in real-time or near real-time

### 4.3 Reliability
- **REQ-REL-001**: All data persists across browser refreshes
- **REQ-REL-002**: System handles network interruptions gracefully
- **REQ-REL-003**: No data loss during normal operation

## 5. User Scenarios

### Scenario 1: Daily Washer Workflow
1. Washer logs in and sees dashboard overview
2. Checks availability toggle (sets to Online)
3. Views pending bookings in "My Bookings" section
4. Accepts a booking and marks it as "In Progress"
5. Completes service and marks booking as "Completed"
6. Views earnings in "Earnings" section to track daily income
7. Updates profile information as needed

### Scenario 2: Earnings Tracking
1. Washer navigates to "Earnings" section
2. Views monthly salary view to see earnings by month
3. Expands booking-level earnings to see detailed breakdown
4. Tracks pending vs received payments
5. Uses filters to view daily, weekly, or monthly earnings

### Scenario 3: Profile Management
1. Washer navigates to "Profile" section
2. Updates contact information or vehicle details
3. Changes availability status between Online/Offline
4. Saves changes and confirms updates are reflected

## 6. Assumptions

- The system already has authentication for washers
- Booking data is available from existing backend services
- Earnings data can be calculated from completed bookings
- Washer profiles already exist in the system
- The frontend is built with React/Next.js and Tailwind CSS
- Backend APIs are available for all required functionality

## 7. Dependencies

- Working authentication system for washers
- Booking management system with API endpoints
- Earnings calculation logic
- User profile management system
- Responsive UI components

## 8. Success Criteria

### Quantitative Metrics
- Dashboard loads within 3 seconds (95% of the time)
- All bookings remain visible after status changes (100% persistence)
- Earnings data updates within 5 seconds of booking completion
- Mobile responsiveness works on screen sizes down to 320px width

### Qualitative Measures
- Washers report improved confidence in the system (measured via survey)
- Reduction in support tickets related to disappearing bookings (target: 80% reduction)
- Washers find earnings tracking intuitive and trustworthy (measured via user testing)
- Navigation feels natural and discoverable to gig workers familiar with similar platforms

### Business Outcomes
- Increased washer engagement with the platform
- Improved washer satisfaction scores
- Reduced operational overhead from booking-related support issues
- Professional presentation suitable for stakeholder demonstration

## 9. Constraints

- Must maintain backward compatibility with existing booking system
- UI must work on both desktop and mobile devices
- Cannot break existing functionality for customers or admin users
- Must follow existing code patterns and architecture
- Timeline must accommodate for proper testing and validation

## 10. Key Entities

- **Washer**: Platform user who performs car washing services
- **Booking**: Service appointment including customer, car, service type, timing
- **Earnings**: Financial compensation for completed services
- **Profile**: Washer personal and professional information
- **Availability**: Washer's online/offline status indicating readiness for work