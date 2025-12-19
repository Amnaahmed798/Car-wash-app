<!-- SYNC IMPACT REPORT:
Version change: 1.0.0 → 1.0.0 (initial constitution for Sandpiper Car Washing App)
Modified principles: None (new project)
Added sections: All sections (new project constitution)
Removed sections: None
Templates requiring updates:
- ✅ .specify/templates/plan-template.md - Updated to reflect new principles
- ✅ .specify/templates/spec-template.md - Updated to reflect new scope
- ✅ .specify/templates/tasks-template.md - Updated to reflect new task types
Templates pending: None
Follow-up TODOs: None
-->

# Sandpiper Car Washing App Constitution

## Core Principles

### I. User-Centric Design
The application must prioritize intuitive user experience with a consistent theme: Dark Blue primary color, White background, Yellow buttons, and Dark Blue button hover effect. All UI elements must follow the specified navigation structure with Home, My Booking, Circular Action Button Page, Packages, and Profile sections.

### II. Mobile-First Architecture
The application must be designed primarily for mobile devices, optimizing for phone number registration/login, OTP verification, and touch-based interactions. All features must be accessible through responsive design principles.

### III. Test-First (NON-NEGOTIABLE)
Every feature must be developed following TDD methodology: Acceptance criteria defined → Tests written → Tests fail → Implementation → Tests pass. The Red-Green-Refactor cycle must be strictly enforced for all code changes.

### IV. Role-Based Access Control
All functionality must enforce proper role-based permissions: Customer (bookings, invoices, cancel/reschedule), Washer (assigned jobs, status updates, earnings), and Admin (full access to users, bookings, payments, commissions). Security checks must be implemented at every access point.

### V. Real-Time Data Synchronization
Booking status updates must be immediately reflected across the system following the flow: Created → Assigned → On The Way → Started → Completed. Cancellation policies must be enforced consistently based on booking status and user role.

### VI. Secure Authentication & Data Protection
Authentication must follow phone number registration with OTP verification (console-generated for development). JWT tokens must be properly managed with secure storage. All sensitive data must be encrypted and comply with privacy regulations.

## Technical Standards

### Tech Stack Requirements
The application must utilize the specified technology stack: Frontend with Next.js, Tailwind CSS, and shadcn/ui; Backend with FastAPI (Python) and Uvicorn; Database with MongoDB; Maps with Google Maps API; Payment processing with Stripe and local gateways.

### Service Customization & Pricing
Dynamic pricing mechanisms must be implemented based on vehicle type (Sedan, SUV, Hatchback, Bike) and selected services (Exterior: Wheel Cleaning, Steam Wash, Water Repellent; Interior: Seat Cleaning, Carpet Detailing, Dashboard Polish). Real-time subtotal calculations must be accurate and responsive.

### Performance & Reliability
The system must maintain high availability with proper error handling, retry mechanisms, and graceful degradation. Response times must meet performance benchmarks with proper caching and optimization strategies.

## Development Workflow

### Code Quality & Standards
All code must follow established patterns with proper documentation, type safety where applicable, and comprehensive error handling. Peer reviews are mandatory for all pull requests with particular attention to security implications.

### Feature Development Process
Features must be developed following the spec-driven approach: Clear acceptance criteria → Unit tests → Integration tests → Implementation → Documentation → Deployment. Each feature must include proper test coverage and monitoring.

### Release & Deployment
All releases must undergo comprehensive testing including unit tests, integration tests, and end-to-end validation. Deployment pipelines must include security scanning, performance testing, and rollback capabilities.

## Governance

This constitution serves as the governing document for all development activities. All team members must comply with these principles. Amendments require formal documentation, stakeholder approval, and migration planning. Code reviews must verify constitutional compliance, and complexity must be justified with clear benefits.

**Version**: 1.0.0 | **Ratified**: 2025-12-19 | **Last Amended**: 2025-12-19