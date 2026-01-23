# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]
**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implement a role-based car washing platform with email-based authentication using Better Auth and PostgreSQL. The system will support three user types: Customer (for booking services), Washer (for accepting jobs and updating status), and Admin (for managing users and bookings). The platform will feature service customization with individual selectable cards, dynamic pricing based on vehicle type (sedan, suv, hatchback, bike), and real-time booking status updates. The backend will use FastAPI with SQLModel ORM and PostgreSQL, while the frontend will be built with Next.js, Tailwind CSS, and shadcn/ui components following a mobile-first responsive design approach.

## Technical Context

**Language/Version**: Python 3.11, TypeScript 5.0, Next.js 14, React 18
**Primary Dependencies**: FastAPI, SQLModel, PostgreSQL, Better Auth, Next.js, Tailwind CSS, shadcn/ui
**Storage**: PostgreSQL (Neon) for backend data, MongoDB for service and pricing data
**Testing**: pytest for backend, Jest/React Testing Library for frontend
**Target Platform**: Web application (customer, washer, admin panels) with mobile-responsive design
**Project Type**: Web application with backend API and frontend UI
**Performance Goals**: <200ms p95 API response time, <2s page load time, 60fps UI interactions
**Constraints**: Must support role-based access control, real-time status updates, secure authentication
**Scale/Scope**: Support 10k+ users, 50+ service types, real-time booking system

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Compliance Verification
- [X] **User-Centric Design**: UI will follow specified theme (Dark Blue primary, White background, Yellow buttons)
- [X] **Mobile-First Architecture**: Responsive design for mobile devices with touch-based interactions
- [X] **Test-First (NON-NEGOTIABLE)**: TDD approach with acceptance criteria → tests → implementation → tests pass
- [X] **Role-Based Access Control**: Customer, Washer, and Admin role enforcement at all access points
- [X] **Real-Time Data Synchronization**: Booking status updates flow: Created → Assigned → On The Way → Started → Completed
- [X] **Secure Authentication & Data Protection**: Email-based authentication with OTP verification, JWT tokens, data encryption
- [X] **Tech Stack Requirements**: FastAPI (Python), Next.js, Tailwind CSS, shadcn/ui, PostgreSQL, Google Maps API, Stripe
- [X] **Service Customization & Pricing**: Dynamic pricing based on vehicle type and selected services
- [X] **Performance & Reliability**: High availability with error handling and graceful degradation

### Gate Requirements
- [X] Authentication system supports email verification (Better Auth with PostgreSQL)
- [X] Role-based access control enforced for Customer, Washer, Admin roles
- [X] Real-time booking status updates implemented
- [X] Service customization with vehicle-type-specific pricing
- [X] Mobile-responsive UI following specified color scheme
- [X] Test-driven development approach followed
- [X] Secure data handling and privacy compliance

## Project Structure

### Documentation (this feature)

```text
specs/002-service-customization/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── database_models.py    # SQLModel database models
│   │   └── auth_models.py        # Authentication-related models
│   ├── repositories/
│   │   ├── base_repository.py    # Base repository pattern
│   │   ├── service_repository.py # Service data access
│   │   └── pricing_repository.py # Pricing data access
│   ├── services/
│   │   ├── service_catalog_service.py  # Business logic for services
│   │   ├── pricing_service.py          # Business logic for pricing
│   │   └── auth_service.py             # Authentication business logic
│   ├── api/
│   │   ├── v1/
│   │   │   ├── services.py    # Service endpoints
│   │   │   ├── pricing.py     # Pricing endpoints
│   │   │   └── auth.py        # Authentication endpoints
│   │   └── deps.py            # Dependency injection
│   ├── database.py            # Database configuration
│   └── main.py                # Application entry point
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contract/
└── requirements.txt

frontend/
├── src/
│   ├── components/
│   │   ├── service-cards/     # Service selection UI components
│   │   ├── auth/              # Authentication UI components
│   │   └── ui/                # Reusable UI components (shadcn/ui)
│   ├── pages/
│   │   ├── services/          # Service customization pages
│   │   ├── auth/              # Authentication pages
│   │   └── dashboard/         # User dashboard pages
│   ├── services/
│   │   ├── api-client.js      # API client implementation
│   │   └── auth-service.js    # Authentication service
│   └── styles/
│       └── globals.css        # Tailwind CSS configuration
├── tests/
├── package.json
└── next.config.js

plans/          # Planning artifacts
├── impl_plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── constitution-check.md

contracts/      # API contracts
└── auth-api.yaml

history/
└── prompts/    # Prompt History Records
    ├── constitution/
    ├── 002-service-customization/
    └── general/
```

**Structure Decision**: Web application with separate backend (FastAPI) and frontend (Next.js) following Option 2 pattern. The backend handles API requests and data management with SQLModel/PostgreSQL, while the frontend provides responsive UI with Next.js, Tailwind CSS, and shadcn/ui components. This separation allows for independent scaling and maintenance of each component.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
