---
id: 1
title: Update Constitution
stage: constitution
date: 2025-12-19
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: misbah
command: sp.constitution
labels: ["constitution","setup","project-initialization"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

```text
Sandpiper Car Washing App

## App Theme
- Primary color: Dark Blue
- Background: White
- Buttons: Yellow
- Button hover: Dark Blue

---

## 1. Navigation Links & Pages

### 1.1 Home
- **Nav Bar**
- **Carousel**
- **4 Circular Round Cards** for services
- **Sliding Cards / Packages** (promotions, membership)

### 1.2 My Booking
- Toggle tabs for **Upcoming** and **Past**

### 1.3 Circular Action Button Page
- **Search Bar**
- **Google Map**
- **Selected Vehicle / Service Card**
- **Date/Time Calendar**
- **Checkout Button**

### 1.4 Packages
- Clickable sliding cards
- **Subscription Card**
  - Duration card
  - Continue button
- **Checkout Details Page**
  - Package Detail Card
  - Payment Method Card
  - Total Price
  - Place Order Button → Confirmation Card
  - Confirmation Button → Redirect to Action Button Page

### 1.5 Profile
- **User Name Card**
- **Account Card**
  - 1 CTA
    - Account Details Fields
    - Change Password CTA
      - Back to page CTA with heading
      - 3 Password Reset Fields
      - Confirm Button
    - Delete Account Button
  - 1 CTA
    - Membership Card → Cancel Membership Button
- **Data Card**
  - 2 CTA
- **Sign Out Button**
  - Privacy Policy
  - Support
    - Back CTA
    - Enter Message Card
    - Send Button

---

## 2. Authentication
- Phone number registration / login
- OTP verification (generated in console for dev)
- JWT issued after OTP success
- Each user can have **one verified phone number**; changing number requires new OTP

---

## 3. Booking Flow
- Booking tabs: Upcoming / Past
- Date & Time selection calendar
- Checkout after location, date, and time slot selection
- Payment: Cash, Card, Wallet, Region-based gateways (Stripe / Local)

---

## 4. Service Customization
- Vehicle selection: Sedan, SUV, Hatchback, Bike
- Fields: Vehicle Number, Model
- Services:
  - Exterior: Wheel Cleaning, Steam Wash, Water Repellent
  - Interior: Seat Cleaning, Carpet Detailing, Dashboard Polish
- Dynamic pricing based on vehicle & services
- Live subtotal

---

## 5. Membership
- Sliding membership cards
- Subscription selection
- Checkout & confirmation

---

## 6. Role-Based Access Control
- Customer: Bookings, invoices, cancel/reschedule
- Washer: Assigned jobs, update status, earnings
- Admin: Full access to users, bookings, payments, commissions

---

## 7. Notifications
- Booking status alerts
- Push / SMS (for production)

---

## 8. Core Data Models

### User
- id, role (customer | washer | admin), full_name, email, phone_number, phone_verified, password_hash, status, created_at

### Vehicle
- id, user_id, type (sedan | suv | hatchback | bike), vehicle_number, model

### Service
- id, name, category (interior | exterior), base_price, enabled

### Booking
- id, user_id, washer_id, vehicle_id, services, status, date, time_slot, location (lat, lng, address), total_price, payment_status, created_at

---

## 9. Booking Status Flow
- Created → Assigned → On The Way → Started → Completed
- Cancellations:
  - Created → Cancelled (Customer/Admin)
  - Assigned → Cancelled (Admin only)
  - Once Started, cannot cancel

---

## 10. Tech Stack
- Frontend: Next.js, Tailwind CSS, shadcn/ui
- Backend: FastAPI (Python), Uvicorn
- Database: MongoDB
- Maps: Google Maps API
- Notifications: OTP console for dev
- Payments: Stripe / Local gateways

---

## 11. Security & Compliance
- Secure authentication
- Encrypted payments
- Role-based access
- Data privacy compliance
```

## Response snapshot

Created a comprehensive constitution for the Sandpiper Car Washing App based on the provided specifications. The constitution includes:

1. Core Principles covering User-Centric Design, Mobile-First Architecture, Test-First approach, Role-Based Access Control, Real-Time Data Synchronization, and Secure Authentication.

2. Technical Standards for the specified tech stack (Next.js, FastAPI, MongoDB, etc.), service customization with dynamic pricing, and performance requirements.

3. Development Workflow guidelines for code quality, feature development process, and release/deployment procedures.

4. Governance section establishing the constitution as the governing document with amendment procedures.

The constitution was created at `.specify/memory/constitution.md` with version 1.0.0, ratified on 2025-12-19.

## Outcome

- ✅ Impact: Created initial project constitution with all specifications incorporated
- 🧪 Tests: none
- 📁 Files: Updated .specify/memory/constitution.md
- 🔁 Next prompts: Ready for spec development and feature planning
- 🧠 Reflection: The constitution effectively captures all the requirements from the user input and establishes clear development principles for the car washing app project.

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin developing the first feature specification