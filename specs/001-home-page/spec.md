# Feature Specification: Sandpiper Car Washing App — Home Page

**Feature Branch**: `001-home-page`
**Created**: 2025-12-19
**Status**: Draft
**Input**: User description: "Sandpiper Car Washing App — Home Page

## Purpose
Quick service discovery and fast booking entry for customers.

## Target Audience
Urban car owners, busy professionals, membership users.

## Success Criteria
- Booking starts in ≤2 taps
- 4 core services visible above the fold
- Membership discoverable within 1 scroll

## Constraints
- Mobile-first
- Theme: Dark Blue (primary), White (bg), Yellow (buttons)
- Stack: Next.js, Tailwind, shadcn/ui

---

## Home Page Sections

### 1. Fixed Bottom Navigation
Icons:
- Home
- Bookings
- Action Button (center, rounded FAB)
- Membership
- Profile

Behavior:
- Always visible
- Active icon highlighted
- Instant page switch

---

### 2. Top Banner & Carousel
- Auto-scrolling banners
- Promotions, discounts, seasonal offers
- Swipe enabled
- Optional deep links

---

### 3. Service Cards (Round Grid)
Services:
- Inside & Outside Wash
- Outside Only
- Full Interior Detail
- Engine Cleaning

Behavior:
- Tap → Service Customization Page
- Selected service pre-filled

---

### 4. Waterless Wash Highlight
- Eco-friendly wash option
- Short description + icon

Behavior:
- Tap → Service Customization Page
- Waterless wash pre-selected

---

### 5. Packages & Promotions
- Horizontal sliding cards
- Bundle offers & discounts

Behavior:
- Tap → Packages Page

---

### 6. Membership Section
- Sliding membership cards
- Plan name, benefits, price

Behavior:
- Tap → Membership Plans Page

---

### 7. Booking Entry CTA
- Center Action Button

Behavior:
- Opens map, search, vehicle & service selection

---

## Not in Scope
- Payments
- Booking history
- Admin / Washer features

## Definition of Done
- All sections render on mobile
- Navigation icons work
- Service, package & membership redirects function correctly"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Access Core Services (Priority: P1)

As an urban car owner, I want to quickly see and access the main car wash services so that I can book a wash efficiently.

**Why this priority**: This is the core functionality that enables users to discover and select services, which is the primary purpose of the home page.

**Independent Test**: Can be fully tested by loading the home page and verifying that the 4 core services are visible above the fold and tapping them navigates to the service customization page.

**Acceptance Scenarios**:

1. **Given** user opens the home page, **When** user views the page, **Then** 4 core service cards (Inside & Outside Wash, Outside Only, Full Interior Detail, Engine Cleaning) are visible above the fold
2. **Given** user sees the service cards, **When** user taps on a service card, **Then** user is navigated to the service customization page with that service pre-selected

---

### User Story 2 - Navigate App Sections (Priority: P1)

As a busy professional, I want to easily navigate between different app sections using the bottom navigation so that I can access bookings, membership, and profile quickly.

**Why this priority**: Navigation is fundamental to the user experience and allows access to all other features of the app.

**Independent Test**: Can be fully tested by verifying the bottom navigation is always visible and clicking each icon navigates to the correct page.

**Acceptance Scenarios**:

1. **Given** user is on the home page, **When** user taps on navigation icons, **Then** user is instantly navigated to the corresponding section (Home, Bookings, Membership, Profile)
2. **Given** user is on any page, **When** user views the screen, **Then** the bottom navigation is always visible with the active icon highlighted

---

### User Story 3 - Discover Promotions (Priority: P2)

As a membership user, I want to see promotional banners and offers on the home page so that I can take advantage of discounts and special deals.

**Why this priority**: This enhances user engagement and drives additional revenue through promotions and packages.

**Independent Test**: Can be fully tested by verifying that promotional banners auto-scroll and can be swiped through.

**Acceptance Scenarios**:

1. **Given** promotional banners exist, **When** user views the home page, **Then** auto-scrolling banners display promotions, discounts, and seasonal offers
2. **Given** user sees banners, **When** user swipes on the banner area, **Then** user can manually navigate through the promotional content

---

### User Story 4 - Access Membership Plans (Priority: P2)

As a user interested in long-term savings, I want to discover membership options on the home page so that I can explore subscription benefits.

**Why this priority**: Membership is a key revenue driver and important for user retention.

**Independent Test**: Can be fully tested by verifying that membership cards are visible within one scroll and tapping them navigates to membership plans.

**Acceptance Scenarios**:

1. **Given** user scrolls on the home page, **When** user reaches the membership section, **Then** sliding membership cards with plan names, benefits, and prices are visible within one scroll
2. **Given** user sees membership cards, **When** user taps on a membership card, **Then** user is navigated to the membership plans page

---

### User Story 5 - Quick Booking Entry (Priority: P1)

As a busy professional, I want to initiate a booking with minimal taps using the center action button so that I can quickly schedule a car wash.

**Why this priority**: This enables the primary user goal of quickly booking a car wash service.

**Independent Test**: Can be fully tested by verifying the center action button opens the booking flow with map, search, and service selection.

**Acceptance Scenarios**:

1. **Given** user is on the home page, **When** user taps the center action button, **Then** the booking flow opens with map, search, vehicle & service selection
2. **Given** user has initiated booking, **When** user completes the booking process, **Then** booking is successfully created with ≤2 taps from the home page

---

### Edge Cases

- What happens when the device is offline and promotional banners cannot load?
- How does the system handle users with accessibility requirements (screen readers, larger text)?
- What occurs when multiple promotional banners are configured but none are active?
- How does the page behave when accessed on different screen sizes?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST display a fixed bottom navigation with Home, Bookings, Action Button (center FAB), Membership, and Profile icons
- **FR-002**: System MUST highlight the active navigation icon and provide instant page switching between sections
- **FR-003**: System MUST display auto-scrolling promotional banners at the top of the home page with swipe functionality
- **FR-004**: System MUST present 4 circular service cards above the fold: Inside & Outside Wash, Outside Only, Full Interior Detail, and Engine Cleaning
- **FR-005**: System MUST navigate to the service customization page when a service card is tapped, with the selected service pre-filled
- **FR-006**: System MUST display a waterless wash highlight section with eco-friendly wash option and icon
- **FR-007**: System MUST navigate to the service customization page when the waterless wash section is tapped, with waterless wash pre-selected
- **FR-008**: System MUST display horizontal sliding cards for packages and promotions that link to the packages page
- **FR-009**: System MUST display sliding membership cards with plan name, benefits, and price within one scroll
- **FR-010**: System MUST navigate to the membership plans page when a membership card is tapped
- **FR-011**: System MUST display a center action button that opens the map, search, vehicle & service selection flow
- **FR-012**: System MUST follow the specified color theme: Dark Blue (primary), White (background), Yellow (buttons), Dark Blue (button hover)
- **FR-013**: System MUST be mobile-first responsive and render properly on mobile devices
- **FR-014**: System MUST ensure booking can be initiated with ≤2 taps from the home page

### Key Entities *(include if feature involves data)*

- **Service**: Represents a car wash service option (Inside & Outside Wash, Outside Only, Full Interior Detail, Engine Cleaning, Waterless Wash)
- **Package**: Represents promotional bundle offers and discounts
- **Membership Plan**: Represents subscription-based car wash plans with benefits and pricing

## Clarifications

### Session 2025-12-19

- Q: What constitutes a "standard mobile connection" for the performance requirement? → A: 3G connection
- Q: What authentication is required to access home page features? → A: Users can browse services but need authentication for booking
- Q: How are the promotional banners managed and updated? → A: Manual update in project
- Q: When selecting a service from the cards, can users also select additional services? → A: Other services remain available for selection (multi-select allowed)
- Q: What should happen when the device is offline? → A: Core functionality remains available but banners show placeholder/fallback

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can initiate a booking from the home page with ≤2 taps
- **SC-002**: All 4 core services are visible above the fold on mobile devices
- **SC-003**: Membership options are discoverable within 1 scroll of the home page
- **SC-004**: 95% of users can successfully navigate between app sections using the bottom navigation
- **SC-005**: 90% of users can access promotional offers and packages from the home page
- **SC-006**: Page loads completely within 3 seconds on 3G mobile connections