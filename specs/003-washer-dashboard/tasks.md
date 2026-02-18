---
description: "Task list for Washer Dashboard feature implementation"
---

# Tasks: Washer Dashboard

**Input**: Design documents from `/specs/003-washer-dashboard/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create washer dashboard page structure in `frontend/app/washer/`
- [x] T002 [P] Set up protected route wrapper for washer dashboard
- [x] T003 [P] Configure washer-specific API endpoints in `backend/src/api/v1/washer.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Create washer dashboard layout with sidebar in `frontend/app/washer/layout.tsx`
- [x] T005 [P] Implement sidebar component with hamburger menu in `frontend/components/washer/Sidebar.tsx`
- [x] T006 [P] Create washer authentication guard function
- [x] T007 Set up washer dashboard API endpoints in `backend/src/api/v1/washer.py`
- [x] T008 Create washer dashboard response models in `backend/src/models/washer_models.py`
- [x] T009 Set up washer-specific database queries in `backend/src/services/washer_service.py`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Dashboard Layout (Priority: P1) 🎯 MVP

**Goal**: Implement the sidebar navigation with hamburger menu and basic dashboard layout

**Independent Test**: User can access the washer dashboard and see the sidebar with navigation items

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T010 [P] [US1] Contract test for dashboard endpoint in `tests/contract/test_washer_dashboard.py`
- [x] T011 [P] [US1] Integration test for washer authentication in `tests/integration/test_washer_auth.py`

### Implementation for User Story 1

- [x] T012 [P] [US1] Create Sidebar component in `frontend/components/washer/Sidebar.tsx`
- [x] T013 [P] [US1] Create Dashboard page in `frontend/app/washer/page.tsx`
- [x] T014 [US1] Implement protected route wrapper for washer dashboard
- [x] T015 [US1] Add navigation items to sidebar (Dashboard, Bookings, Earnings, Profile)
- [x] T016 [US1] Add hamburger menu functionality for mobile responsiveness
- [x] T017 [US1] Style sidebar according to specified color scheme (Dark Blue primary)

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Bookings Module (Priority: P2)

**Goal**: Display all assigned washer bookings with persistent visibility and ability to update status

**Independent Test**: User can see all their bookings and update booking status

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [x] T018 [P] [US2] Contract test for bookings endpoint in `tests/contract/test_washer_bookings.py`
- [x] T019 [P] [US2] Integration test for booking status updates in `tests/integration/test_booking_updates.py`

### Implementation for User Story 2

- [x] T020 [P] [US2] Create BookingCard component in `frontend/components/washer/BookingCard.tsx`
- [x] T021 [P] [US2] Create Bookings page in `frontend/app/washer/bookings/page.tsx`
- [x] T022 [US2] Implement booking list display with all assigned bookings
- [x] T023 [US2] Add booking details display (customer name, service type, date & time, status)
- [x] T024 [US2] Implement booking status update functionality (accept, start, complete)
- [x] T025 [US2] Add API calls for fetching and updating bookings in `frontend/lib/api/washer.ts`
- [x] T026 [US2] Implement backend endpoints for washer bookings in `backend/src/api/v1/washer.py`
- [x] T027 [US2] Ensure bookings remain visible after status updates

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Earnings Module (Priority: P3)

**Goal**: Calculate and display earnings from completed bookings with monthly salary view

**Independent Test**: User can see their earnings broken down by month with payment status

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [x] T028 [P] [US3] Contract test for earnings endpoint in `tests/contract/test_washer_earnings.py`
- [x] T029 [P] [US3] Integration test for earnings calculation in `tests/integration/test_earnings_calc.py`

### Implementation for User Story 3

- [x] T030 [P] [US3] Create EarningsSummary component in `frontend/components/washer/EarningsSummary.tsx`
- [x] T031 [P] [US3] Create Earnings page in `frontend/app/washer/earnings/page.tsx`
- [x] T032 [US3] Implement total earnings summary display
- [x] T033 [US3] Add date range filters (daily, weekly, monthly)
- [x] T034 [US3] Create monthly salary view with payment status badges
- [x] T035 [US3] Implement earnings API calls in `frontend/lib/api/washer.ts`
- [x] T036 [US3] Implement backend earnings calculation endpoints in `backend/src/api/v1/washer.py`
- [x] T037 [US3] Add earnings calculation logic in `backend/src/services/washer_service.py`

**Checkpoint**: At this point, User Stories 1, 2 AND 3 should all work independently

---

## Phase 6: User Story 4 - Profile Module (Priority: P4)

**Goal**: Display and allow updates to washer profile information with availability toggle

**Independent Test**: User can view and update their profile information and availability status

### Tests for User Story 4 (OPTIONAL - only if tests requested) ⚠️

- [x] T038 [P] [US4] Contract test for profile endpoint in `tests/contract/test_washer_profile.py`
- [x] T039 [P] [US4] Integration test for profile updates in `tests/integration/test_profile_updates.py`

### Implementation for User Story 4

- [x] T040 [P] [US4] Create Profile page in `frontend/app/washer/profile/page.tsx`
- [x] T041 [P] [US4] Create AvailabilityToggle component in `frontend/components/washer/AvailabilityToggle.tsx`
- [x] T042 [US4] Display washer profile details (name, contact info, vehicle details)
- [x] T043 [US4] Implement profile update functionality
- [x] T044 [US4] Add availability toggle (online/offline) with reason field
- [x] T045 [US4] Implement profile API calls in `frontend/lib/api/washer.ts`
- [x] T046 [US4] Implement backend profile endpoints in `backend/src/api/v1/washer.py`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 7: User Story 5 - Data & Logic (Priority: P5)

**Goal**: Implement centralized state management and ensure data persistence and proper state transitions

**Independent Test**: Data remains consistent across page refreshes and status updates trigger appropriate state changes

### Tests for User Story 5 (OPTIONAL - only if tests requested) ⚠️

- [x] T047 [P] [US5] Contract test for state management in `tests/contract/test_state_management.py`
- [x] T048 [P] [US5] Integration test for data persistence in `tests/integration/test_data_persistence.py`

### Implementation for User Story 5

- [x] T049 [P] [US5] Create washer dashboard custom hook in `frontend/hooks/useWasherDashboard.ts`
- [x] T050 [P] [US5] Implement centralized state for bookings and earnings
- [x] T051 [US5] Ensure earnings update only after booking completion
- [x] T052 [US5] Add data persistence mechanisms (local storage or similar)
- [x] T053 [US5] Implement proper error handling for all washer operations
- [x] T054 [US5] Add loading states and error boundaries

**Checkpoint**: All user stories now have robust data management and state handling

---

## Phase 8: User Story 6 - UX & Polish (Priority: P6)

**Goal**: Add loading states, empty states, and ensure clean, professional UI matching real-world washer dashboard behavior

**Independent Test**: User experience is smooth with proper loading indicators and professional appearance

### Tests for User Story 6 (OPTIONAL - only if tests requested) ⚠️

- [x] T055 [P] [US6] Contract test for UX elements in `tests/contract/test_ux_elements.py`
- [x] T056 [P] [US6] Integration test for loading states in `tests/integration/test_loading_states.py`

### Implementation for User Story 6

- [x] T057 [P] [US6] Add loading states for all API calls
- [x] T058 [P] [US6] Implement empty states for bookings and earnings
- [x] T059 [US6] Add success/error notifications for user actions
- [x] T060 [US6] Ensure UI matches professional washer dashboard standards
- [x] T061 [US6] Add responsive behavior for all components
- [x] T062 [US6] Implement proper error handling and user feedback

**Checkpoint**: Complete washer dashboard with polished UX is now functional

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T063 [P] Documentation updates for washer dashboard in `docs/washer-dashboard.md`
- [x] T064 Code cleanup and refactoring across all washer components
- [x] T065 Performance optimization for dashboard loading and updates
- [x] T066 [P] Additional unit tests (if requested) in `tests/unit/`
- [x] T067 Security hardening for washer endpoints
- [x] T068 Run quickstart.md validation for washer dashboard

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
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable
- **User Story 4 (P4)**: Can start after Foundational (Phase 2) - May integrate with previous stories but should be independently testable
- **User Story 5 (P5)**: Can start after Foundational (Phase 2) - Integrates with all previous stories
- **User Story 6 (P6)**: Can start after Foundational (Phase 2) - Enhances all previous stories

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
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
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