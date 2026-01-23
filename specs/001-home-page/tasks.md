# Tasks: Sandpiper Car Washing App Home Page

**Feature**: Home Page UI for service discovery and booking entry
**Branch**: `001-home-page` | **Date**: 2025-12-19
**Input**: Feature specification and implementation plan from `/specs/001-home-page/`

## Implementation Strategy

Build a fast, mobile-first Home Page UI for service discovery and booking entry using Next.js only. The implementation follows a progressive enhancement approach:
- **MVP Scope**: User Story 1 (Access Core Services) and User Story 2 (Navigate App Sections) for basic functionality
- **Incremental Delivery**: Add promotional, membership, and booking features in subsequent phases
- **Test-First**: Each user story is independently testable with clear acceptance criteria

## Dependencies

User stories have minimal dependencies - most features are independent. The foundational components (layout, theme, navigation) must be completed before individual user stories.

### Story Completion Order
1. Setup and foundational tasks (required for all stories)
2. User Story 2 (Navigation) - needed for all other stories to work properly
3. User Story 1 (Core Services) - core functionality
4. User Story 3 (Promotions) - enhances experience
5. User Story 4 (Membership) - adds value
6. User Story 5 (Booking Entry) - completes the flow
7. Polish and cross-cutting concerns

### Parallel Execution Examples
- [P] Tasks can be executed in parallel when they modify different files/components
- Components can be developed in parallel after foundational setup: banner-carousel, service-cards, package-slider, membership-slider, bottom-navigation

## Phase 1: Setup

### Goal
Initialize project structure and install required dependencies per implementation plan.

- [X] T001 Create frontend directory structure per plan.md
- [X] T002 Install Next.js 14, React, React DOM dependencies
- [X] T003 Install Tailwind CSS and related development dependencies
- [X] T004 Install shadcn/ui and related dependencies (lucide-react, class-variance-authority, etc.)
- [X] T005 Install Embla Carousel for banner/carousel functionality
- [X] T006 Configure Tailwind CSS with color theme per quickstart.md
- [X] T007 Initialize Next.js app router structure in frontend/app/
- [X] T008 Create lib/types.ts for TypeScript type definitions
- [X] T009 Create lib/utils.ts for utility functions
- [X] T010 Create styles/globals.css with base styles

## Phase 2: Foundational

### Goal
Establish core layout, theme, and data structures needed by all user stories.

- [X] T011 [P] Create types in lib/types.ts for Service, Package, Membership Plan, Banner, Navigation Item
- [X] T012 [P] Create static data in lib/data.ts for services (4 core services from spec)
- [X] T013 [P] Create static data in lib/data.ts for packages and promotions
- [X] T014 [P] Create static data in lib/data.ts for membership plans
- [X] T015 [P] Create static data in lib/data.ts for banners
- [X] T016 [P] Create static data in lib/data.ts for navigation items
- [X] T017 Create base layout in app/layout.tsx with mobile-first approach
- [X] T018 Create main home page in app/page.tsx with basic structure
- [X] T019 [P] Create shared UI components directory in app/components/ui/
- [X] T020 Implement color theme variables in globals.css per spec requirements

## Phase 3: User Story 1 - Access Core Services (Priority: P1)

### Goal
Enable users to quickly see and access the main car wash services as specified in user story 1.

**Independent Test**: Can be fully tested by loading the home page and verifying that the 4 core services are visible above the fold and tapping them navigates to the service customization page.

- [X] T021 [P] [US1] Create service-cards component in app/components/home/service-cards.tsx
- [X] T022 [P] [US1] Implement circular grid layout for service cards with Tailwind
- [X] T023 [P] [US1] Add service card data mapping with name, description, icon
- [X] T024 [P] [US1] Style service cards with dark blue/yellow theme per spec
- [X] T025 [US1] Integrate service cards into main home page layout
- [X] T026 [US1] Ensure 4 service cards are visible above the fold (SC-002)
- [X] T027 [P] [US1] Create waterless wash highlight component in app/components/home/waterless-wash.tsx
- [X] T028 [P] [US1] Style waterless wash component with eco-friendly theme
- [X] T029 [US1] Add navigation functionality to service cards (tap → service customization)
- [X] T030 [US1] Implement service pre-fill functionality when navigating from cards
- [X] T031 [US1] Add multi-select capability for services (per clarification)
- [X] T032 [US1] Test service card visibility and tap functionality

## Phase 4: User Story 2 - Navigate App Sections (Priority: P1)

### Goal
Implement bottom navigation with center FAB for easy access to app sections as specified in user story 2.

**Independent Test**: Can be fully tested by verifying the bottom navigation is always visible and clicking each icon navigates to the correct page.

- [X] T033 [P] [US2] Create bottom-navigation component in app/components/home/bottom-navigation.tsx
- [X] T034 [P] [US2] Implement fixed bottom navigation with Home, Bookings, Action Button, Membership, Profile icons
- [X] T035 [P] [US2] Add center FAB (Floating Action Button) for booking entry
- [X] T036 [P] [US2] Style navigation with dark blue/yellow theme per spec
- [X] T037 [P] [US2] Implement active icon highlighting functionality
- [X] T038 [US2] Add instant page switching for navigation icons
- [X] T039 [US2] Ensure navigation is always visible (FR-001, FR-002)
- [X] T040 [US2] Test navigation functionality across all icons
- [X] T041 [US2] Verify 95% navigation success rate (SC-004)

## Phase 5: User Story 3 - Discover Promotions (Priority: P2)

### Goal
Display promotional banners and offers on the home page as specified in user story 3.

**Independent Test**: Can be fully tested by verifying that promotional banners auto-scroll and can be swiped through.

- [X] T042 [P] [US3] Create banner-carousel component in app/components/home/banner-carousel.tsx
- [X] T043 [P] [US3] Integrate Embla Carousel for banner functionality
- [X] T044 [P] [US3] Implement auto-scroll behavior (5-7 seconds per slide)
- [X] T045 [P] [US3] Add swipe gesture support for manual navigation
- [X] T046 [P] [US3] Add dot indicators for position awareness
- [X] T047 [P] [US3] Implement pause on user interaction
- [X] T048 [US3] Add banner data mapping with title, subtitle, image, CTA
- [X] T049 [US3] Style carousel with dark blue/yellow theme per spec
- [X] T050 [US3] Implement fallback content for offline mode (per clarification)
- [X] T051 [US3] Add accessibility features (keyboard nav, screen reader support)
- [X] T052 [US3] Test auto-scroll and swipe functionality
- [X] T053 [US3] Verify 90% user access to promotional offers (SC-005)

## Phase 6: User Story 4 - Access Membership Plans (Priority: P2)

### Goal
Display membership options on the home page as specified in user story 4.

**Independent Test**: Can be fully tested by verifying that membership cards are visible within one scroll and tapping them navigates to membership plans.

- [X] T054 [P] [US4] Create membership-slider component in app/components/home/membership-slider.tsx
- [X] T055 [P] [US4] Implement horizontal sliding cards for membership plans
- [X] T056 [P] [US4] Add membership data mapping with plan name, benefits, price
- [X] T057 [P] [US4] Style membership cards with dark blue/yellow theme per spec
- [X] T058 [US4] Ensure membership cards are visible within one scroll (SC-003)
- [X] T059 [US4] Add navigation functionality to membership cards (tap → membership plans)
- [X] T060 [US4] Test membership card visibility and tap functionality
- [X] T061 [US4] Add accessibility features for membership cards

## Phase 7: User Story 5 - Quick Booking Entry (Priority: P1)

### Goal
Enable booking initiation with minimal taps using the center action button as specified in user story 5.

**Independent Test**: Can be fully tested by verifying the center action button opens the booking flow with map, search, and service selection.

- [X] T062 [P] [US5] Enhance center FAB functionality in bottom-navigation.tsx
- [X] T063 [P] [US5] Implement booking flow navigation from FAB
- [X] T064 [P] [US5] Add map, search, vehicle & service selection flow
- [X] T065 [US5] Ensure booking can be initiated with ≤2 taps from home page (SC-001, FR-014)
- [X] T066 [US5] Test booking flow accessibility and performance
- [X] T067 [US5] Verify booking flow works with service pre-selection

## Phase 8: User Story 6 - Packages & Promotions

### Goal
Display horizontal sliding cards for packages and promotions as specified in functional requirements.

- [X] T068 [P] [US6] Create package-slider component in app/components/home/package-slider.tsx
- [X] T069 [P] [US6] Implement horizontal sliding cards for packages
- [X] T070 [P] [US6] Add package data mapping with title, description, benefits, price
- [X] T071 [P] [US6] Style package cards with dark blue/yellow theme per spec
- [X] T072 [US6] Add navigation functionality to package cards (tap → packages page)
- [X] T073 [US6] Test package card visibility and tap functionality
- [X] T074 [US6] Add accessibility features for package cards

## Phase 9: Polish & Cross-Cutting Concerns

### Goal
Complete the implementation with performance, accessibility, and quality enhancements.

- [X] T075 Implement responsive design for all components (FR-013)
- [X] T076 Optimize for 3G connection performance (SC-006)
- [X] T077 Add accessibility features (WCAG 2.1 AA compliance)
- [X] T078 Implement reduced motion support
- [X] T079 Add proper ARIA labels for all interactive elements
- [X] T080 Optimize images and assets for performance
- [X] T081 Implement proper error handling and fallbacks
- [X] T082 Add loading states for all components
- [X] T083 Test on multiple mobile screen sizes
- [X] T084 Implement offline capability with fallback content
- [X] T085 Run Lighthouse audit and achieve ≥85 score
- [X] T086 Test complete user flow from home page to booking
- [X] T087 Verify all functional requirements are met (FR-001 through FR-014)
- [X] T088 Conduct final testing on mobile devices
- [X] T089 Document any remaining implementation notes