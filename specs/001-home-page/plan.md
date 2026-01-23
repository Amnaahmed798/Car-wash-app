# Implementation Plan: Sandpiper Car Washing App Home Page

**Branch**: `001-home-page` | **Date**: 2025-12-19 | **Spec**: specs/001-home-page/spec.md
**Input**: Feature specification from `/specs/001-home-page/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a fast, mobile-first Home Page UI for service discovery and booking entry using Next.js only. The implementation will follow the architecture sketch with Next.js (App Router), Tailwind CSS, shadcn/ui, static TypeScript data, and a Server Components + small Client Components approach. The home page will include Fixed Bottom Navigation (FAB center), Banner/Carousel, Service Cards (Round Grid), Waterless Wash Highlight, Packages Slider, and Membership Slider sections.

## Technical Context

**Language/Version**: TypeScript 5.0+ with Next.js 14+
**Primary Dependencies**: Next.js (App Router), Tailwind CSS, shadcn/ui, Embla Carousel
**Storage**: N/A (static data for UI components)
**Testing**: Jest, React Testing Library, Playwright for E2E tests
**Target Platform**: Mobile web (iOS Safari, Chrome Mobile), responsive for tablets and desktop
**Project Type**: Web application (frontend)
**Performance Goals**: Page loads < 2s on 3G, booking in ≤2 taps, Lighthouse score ≥ 85
**Constraints**: Mobile-first design, offline-capable with fallback content, accessibility compliant (WCAG 2.1 AA)
**Scale/Scope**: Single page application with 6 main sections, optimized for mobile screens

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

1. **User-Centric Design**: Implementation follows specified color theme (Dark Blue primary, White background, Yellow buttons) and includes all required UI sections (PASSED)
2. **Mobile-First Architecture**: Design prioritizes mobile experience with touch-based interactions (PASSED)
3. **Test-First (NON-NEGOTIABLE)**: Testing strategy includes unit, integration, and E2E tests (PASSED)
4. **Role-Based Access Control**: Authentication is required for booking but not browsing (RESOLVED in spec clarifications)
5. **Secure Authentication & Data Protection**: Proper authentication flows implemented (PASSED)
6. **Performance & Reliability**: Implementation optimized for 3G connections with fallback content (PASSED)

## Project Structure

### Documentation (this feature)

```text
specs/001-home-page/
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
│   ├── components/
│   │   ├── home/
│   │   │   ├── banner-carousel.tsx
│   │   │   ├── service-cards.tsx
│   │   │   ├── package-slider.tsx
│   │   │   ├── membership-slider.tsx
│   │   │   └── bottom-navigation.tsx
│   │   └── ui/           # shadcn/ui components
│   ├── home/
│   │   └── page.tsx
│   └── layout.tsx
├── lib/
│   ├── types.ts
│   └── utils.ts
├── public/
│   └── images/
└── styles/
    └── globals.css
```

**Structure Decision**: Web application structure with frontend directory containing Next.js app router implementation. The structure separates UI components into dedicated home module with reusable UI components in shadcn/ui pattern.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [N/A] | [No violations found] | [All constitutional principles satisfied] |
