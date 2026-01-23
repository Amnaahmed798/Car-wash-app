---
description: "Task list for Service Customization feature implementation"
---

# Tasks: Service Customization

**Input**: Design documents from `/specs/[###-feature-name]/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The feature specification includes test-first approach (constitution requirement III), so test tasks are included.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/`
- **Frontend components**: `frontend/components/`
- **Frontend app pages**: `frontend/app/`
- **Backend models**: `backend/src/models/`
- **Backend services**: `backend/src/services/`
- **Backend API**: `backend/src/api/`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create frontend directory structure per implementation plan
- [X] T002 Create backend directory structure per implementation plan
- [ ] T003 [P] Initialize Next.js project in frontend/ with TypeScript
- [ ] T004 [P] Initialize FastAPI project in backend/ with Python dependencies
- [ ] T005 [P] Configure Tailwind CSS with white-blue-yellow theme in frontend/
- [ ] T006 [P] Set up MongoDB connection in backend/src/config/database.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T007 Create TypeScript type definitions for Service entity in frontend/lib/types.ts
- [X] T008 Create TypeScript type definitions for Pricing entity in frontend/lib/types.ts
- [X] T009 Create TypeScript type definitions for Vehicle entity in frontend/lib/types.ts
- [X] T010 [P] Create Service model in backend/src/models/service.py
- [X] T011 [P] Create Pricing model in backend/src/models/pricing.py
- [X] T012 [P] Create Vehicle model in backend/src/models/vehicle.py
- [X] T013 Create constants for vehicle types in frontend/lib/constants.ts
- [X] T014 Set up API routing structure in backend/src/api/v1/
- [X] T015 Configure CORS and middleware in backend/src/main.py
- [X] T016 Create utility functions for price calculation in frontend/lib/utils.ts

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Select Exterior Services (Priority: P1) 🎯 MVP

**Goal**: Enable users to browse and select exterior services using individual cards with clear pricing information

**Independent Test**: User can view service cards with names, descriptions, and prices, and can select/deselect services with visual feedback.

### Tests for User Story 1 (Test-First approach required) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T017 [P] [US1] Unit test for ServiceCard component in frontend/components/service/__tests__/service-card.test.tsx
- [ ] T018 [P] [US1] Integration test for service selection in frontend/app/customize/__tests__/selection.test.tsx
- [ ] T019 [P] [US1] Contract test for pricing API in backend/tests/contract/test_pricing.py

### Implementation for User Story 1

- [X] T020 [P] [US1] Create ServiceCard component in frontend/components/service/service-card.tsx
- [X] T021 [P] [US1] Create ServiceCard styles with white-blue-yellow theme in frontend/components/service/service-card.tsx
- [X] T022 [US1] Create service card data structure in frontend/lib/types.ts (extends existing)
- [X] T023 [US1] Implement GET /api/v1/pricing endpoint in backend/src/api/v1/pricing.py
- [X] T024 [US1] Create PricingService in backend/src/services/pricing_service.py
- [X] T025 [US1] Create ServiceCatalogService in backend/src/services/service_catalog_service.py
- [X] T026 [US1] Add vehicle type validation to pricing endpoint in backend/src/api/v1/pricing.py
- [X] T027 [US1] Create frontend service to fetch pricing data in frontend/lib/services/pricing-service.ts
- [X] T028 [US1] Implement service selection state management in frontend/app/customize/page.tsx
- [X] T029 [US1] Add visual feedback for selected state (border + checkmark) in frontend/components/service/service-card.tsx
- [X] T030 [US1] Implement unselected state styling in frontend/components/service/service-card.tsx

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Multi-Select Services (Priority: P1)

**Goal**: Enable users to select multiple exterior services simultaneously to customize their car wash with several add-ons

**Independent Test**: User can select multiple services at the same time and see all selections reflected visually.

### Tests for User Story 2 (Test-First approach required) ⚠️

- [ ] T031 [P] [US2] Unit test for multi-select functionality in frontend/components/service/__tests__/service-card.test.tsx
- [ ] T032 [P] [US2] Integration test for multiple service selection in frontend/app/customize/__tests__/selection.test.tsx
- [ ] T033 [P] [US2] Unit test for selection state management in frontend/lib/__tests__/utils.test.ts

### Implementation for User Story 2

- [X] T034 [P] [US2] Update ServiceCard component to support multi-select in frontend/components/service/service-card.tsx
- [ ] T035 [US2] Create service selection context in frontend/app/customize/context.tsx
- [X] T036 [US2] Implement multi-select state management in frontend/app/customize/page.tsx
- [X] T037 [US2] Add visual feedback for multiple selections in frontend/components/service/service-card.tsx
- [X] T038 [US2] Create utility function to manage selected services in frontend/lib/utils.ts
- [X] T039 [US2] Update pricing API to handle multiple service selection in backend/src/api/v1/pricing.py
- [X] T040 [US2] Add validation for multi-selection in backend/src/services/pricing_service.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - View Service Pricing by Vehicle Type (Priority: P2)

**Goal**: Enable users to see different pricing based on their vehicle type to pay the correct amount for the service on their specific vehicle

**Independent Test**: User can see different prices for the same service based on vehicle type selection.

### Tests for User Story 3 (Test-First approach required) ⚠️

- [ ] T041 [P] [US3] Unit test for vehicle type pricing in frontend/lib/__tests__/utils.test.ts
- [ ] T042 [P] [US3] Integration test for vehicle type pricing display in frontend/app/customize/__tests__/pricing.test.tsx
- [ ] T043 [P] [US3] Unit test for vehicle type validation in backend/tests/unit/test_pricing_service.py

### Implementation for User Story 3

- [X] T044 [P] [US3] Create VehicleSelector component in frontend/components/vehicle/vehicle-selector.tsx
- [X] T045 [US3] Add vehicle type state management in frontend/app/customize/page.tsx
- [X] T046 [US3] Update pricing fetch to include vehicle type parameter in frontend/lib/services/pricing-service.ts
- [X] T047 [US3] Implement dynamic pricing update based on vehicle type in frontend/app/customize/page.tsx
- [X] T048 [US3] Update backend pricing service to calculate prices by vehicle type in backend/src/services/pricing_service.py
- [X] T049 [US3] Add vehicle type validation to pricing endpoint in backend/src/api/v1/pricing.py
- [X] T050 [US3] Create vehicle type constants and validation in frontend/lib/constants.ts

**Checkpoint**: At this point, User Stories 1, 2 AND 3 should all work independently

---

## Phase 6: User Story 4 - Real-time Price Calculation (Priority: P2)

**Goal**: Enable users to see the total price update instantly when they select/deselect services to know the final cost immediately

**Independent Test**: User can see the total price change in real-time as they make selections.

### Tests for User Story 4 (Test-First approach required) ⚠️

- [ ] T051 [P] [US4] Unit test for real-time subtotal calculation in frontend/lib/__tests__/utils.test.ts
- [ ] T052 [P] [US4] Integration test for subtotal updates in frontend/app/customize/__tests__/pricing.test.tsx
- [ ] T053 [P] [US4] Unit test for pricing calculation service in backend/tests/unit/test_pricing_service.py

### Implementation for User Story 4

- [X] T054 [P] [US4] Create PricingDisplay component in frontend/components/pricing/pricing-display.tsx
- [X] T055 [US4] Implement real-time subtotal calculation in frontend/app/customize/page.tsx
- [X] T056 [US4] Add performance optimization for real-time updates (≤100ms) in frontend/app/customize/page.tsx
- [X] T057 [US4] Create subtotal calculation utility in frontend/lib/utils.ts
- [X] T058 [US4] Update pricing service to handle subtotal calculations in backend/src/services/pricing_service.py
- [X] T059 [US4] Add GET /api/v1/selection/confirm endpoint in backend/src/api/v1/pricing.py
- [X] T060 [US4] Implement confirmation logic in frontend/components/pricing/confirmation-button.tsx

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T061 [P] Documentation updates for service customization in docs/service-customization.md
- [X] T062 Error handling implementation for pricing data unavailability in frontend/components/service/service-card.tsx
- [X] T063 [P] Add retry functionality for failed pricing requests in frontend/lib/services/pricing-service.ts
- [X] T064 [P] Add loading states and skeleton loaders in frontend/components/service/service-card.tsx
- [X] T065 Add accessibility features (44px touch targets) in frontend/components/service/service-card.tsx
- [ ] T066 [P] Add unit tests for all backend services in backend/tests/unit/
- [ ] T067 Add E2E tests for complete user flow in frontend/tests/e2e/
- [X] T068 Performance optimization for service catalog loading (<500ms) in frontend/app/customize/page.tsx
- [X] T069 Run quickstart.md validation and update if needed

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Builds on US1 components
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1/US2/US3 but should be independently testable

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all tests for User Story 1 together:
Task: "Unit test for ServiceCard component in frontend/components/service/__tests__/service-card.test.tsx"
Task: "Integration test for service selection in frontend/app/customize/__tests__/selection.test.tsx"
Task: "Contract test for pricing API in backend/tests/contract/test_pricing.py"

# Launch all components for User Story 1 together:
Task: "Create ServiceCard component in frontend/components/service/service-card.tsx"
Task: "Create ServiceCard styles with white-blue-yellow theme in frontend/components/service/service-card.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
   - Developer D: User Story 4
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence