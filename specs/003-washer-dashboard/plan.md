# Implementation Plan: Washer Dashboard

**Branch**: `003-washer-dashboard` | **Date**: 2026-01-23 | **Spec**: [specs/003-washer-dashboard/spec.md](/home/misbah/projects/car_wash/specs/003-washer-dashboard/spec.md)
**Input**: Feature specification from `/specs/003-washer-dashboard/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a professional Washer Dashboard with persistent booking visibility, earnings tracking, and structured navigation. The dashboard will provide washers with clear visibility into bookings, earnings, and profile management following real-world service platform standards. Key features include a sidebar-based interface with hamburger menu, persistent booking lists that never disappear, earnings tracking with day/week/month grouping, and professional UX similar to real washer/service dashboards.

## Technical Context

**Language/Version**: TypeScript 5.0, Python 3.12
**Primary Dependencies**: Next.js 14, React 18, Tailwind CSS, shadcn/ui, FastAPI, SQLModel
**Storage**: PostgreSQL (NeonDB) for backend, browser local storage for frontend state
**Testing**: Jest for frontend, pytest for backend
**Target Platform**: Web application (responsive for mobile/desktop)
**Project Type**: Web application (frontend + backend)
**Performance Goals**: Dashboard loads within 3 seconds, real-time booking updates, responsive UI
**Constraints**: Must maintain backward compatibility, mobile-responsive design, secure authentication
**Scale/Scope**: Support for multiple washers, persistent booking data, real-time earnings tracking

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Based on the Sandpiper Car Washing App Constitution:

- ✅ **User-Centric Design**: Dashboard will follow specified color scheme (Dark Blue primary, White background, Yellow buttons) and intuitive navigation
- ✅ **Mobile-First Architecture**: Responsive design for washer mobile usage, optimized touch interactions
- ✅ **Test-First (NON-NEGOTIABLE)**: TDD approach will be followed with acceptance criteria → tests → implementation
- ✅ **Role-Based Access Control**: Proper washer permissions for assigned jobs, status updates, earnings
- ✅ **Real-Time Data Synchronization**: Booking status updates will be immediately reflected across system
- ✅ **Secure Authentication & Data Protection**: JWT tokens and secure data handling for washer information
- ✅ **Tech Stack Requirements**: Utilizing Next.js, Tailwind CSS, shadcn/ui for frontend; FastAPI, Python for backend
- ✅ **Performance & Reliability**: Proper error handling and graceful degradation for washer dashboard

## Project Structure

### Documentation (this feature)

```text
specs/003-washer-dashboard/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
frontend/
├── app/
│   ├── washer/
│   │   ├── page.tsx              # Washer dashboard overview
│   │   ├── bookings/
│   │   │   ├── page.tsx          # My bookings section
│   │   │   └── [...status]/
│   │   │       └── page.tsx      # Filtered bookings by status
│   │   ├── earnings/
│   │   │   ├── page.tsx          # Earnings overview
│   │   │   └── monthly/
│   │   │       └── page.tsx      # Monthly salary view
│   │   └── profile/
│   │       └── page.tsx          # Profile management
│   └── layout.tsx                 # Main layout with sidebar
├── components/
│   ├── washer/
│   │   ├── Sidebar.tsx            # Collapsible sidebar with hamburger
│   │   ├── BookingCard.tsx        # Individual booking display
│   │   ├── EarningsSummary.tsx    # Earnings overview cards
│   │   └── AvailabilityToggle.tsx # Online/Offline status toggle
│   └── ui/                        # shadcn/ui components
├── lib/
│   ├── api/
│   │   └── washer.ts              # Washer-specific API functions
│   └── types/
│       └── washer.ts              # Washer-specific TypeScript interfaces
└── hooks/
    └── useWasherDashboard.ts      # Custom hook for dashboard state

backend/
└── src/
    ├── api/
    │   └── v1/
    │       └── washer.py          # Washer-specific API endpoints
    ├── models/
    │   └── washer_models.py       # Washer-related data models
    └── services/
        └── washer_service.py      # Business logic for washer features
```

**Structure Decision**: Selected web application structure with separate frontend and backend. The washer dashboard will be implemented as a protected section in the frontend with dedicated API endpoints in the backend. The sidebar navigation will be implemented as a reusable component with responsive behavior for mobile-first design.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| N/A | N/A | N/A |
