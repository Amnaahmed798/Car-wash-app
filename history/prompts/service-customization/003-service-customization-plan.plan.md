---
id: 3
title: service-customization-plan
stage: plan
date_iso: 2025-12-20
surface: agent
model: claude-sonnet-4-5-20250929
feature: service-customization
branch: 002-service-customization
user: misbah
command: /sp.plan
labels: ["planning", "service-customization", "car-wash", "api-design", "data-model"]
links:
  spec: "/home/misbah/projects/car_wash/specs/002-service-customization/spec.md"
  ticket: null
  adr: null
  pr: null
files_yaml: |
  - /home/misbah/projects/car_wash/specs/002-service-customization/plan.md
  - /home/misbah/projects/car_wash/specs/002-service-customization/research.md
  - /home/misbah/projects/car_wash/specs/002-service-customization/data-model.md
  - /home/misbah/projects/car_wash/specs/002-service-customization/quickstart.md
  - /home/misbah/projects/car_wash/specs/002-service-customization/contracts/pricing-api.yaml
tests_yaml: |
  - constitution compliance check
  - technical context validation
  - api contract validation
prompt_text: |
  /sp.plan Car-Wash-Service-Customization

  title: Service Customization Plan
  product: Car Wash Application
  feature: Services (Service Cards, Vehicle Selection, Dynamic Pricing)
  linked_from: Home → Service Cards
  audience: Product, Design, Frontend, Backend

  ---

  ## 1. Purpose

  Enable users to:
  - Select or add a vehicle
  - Choose exterior and interior services
  - View dynamic pricing per service and subtotal
  - Confirm selections and proceed to the next page

  Follow principles:
  - Accuracy (pricing verified)
  - Clarity (UI easy to understand)
  - Reproducibility (actions tracked)
  - Realistic production-ready design

  ---

  ## 2. Scope

  ### Included
  - Vehicle selection & addition
  - Exterior & interior service cards
  - Pricing per service by vehicle type
  - Dynamic subtotal updates
  - Confirmation button with navigation to next page

  ### Out of Scope
  - Payment handling (handled later)
  - Advanced promotions or discounts
  - Multi-language support (future enhancement)

  ---

  ## 3. User Stories

  1. As a user, I can **select an existing vehicle** or add a new one so that services can be customized.
  2. As a user, I can **view all exterior and interior services as cards** with prices displayed.
  3. As a user, I can **select multiple services** and see the subtotal update instantly.
  4. As a user, I can **confirm my service selections** and navigate to the next page.
  5. As a user, I see **friendly error messages** if pricing data or service cards fail to load.

  ---

  ## 4. Vehicle Selection

  - **Existing vehicles**: list with radio buttons, show vehicle type, number, and model
  - **Add vehicle**:
    - Vehicle type: Sedan, SUV, Hatchback, Bike
    - Vehicle number (required, alphanumeric, max 10)
    - Vehicle model (required, max 30)
  - **Image placeholder**: `[IMAGE: Vehicle selection cards with Add Vehicle option]`

  ---

  ## 5. Service Customization

  ### Exterior Services (cards with price below)
  - Wheel Cleaning
  - Steam Wash
  - Water Repellent

  ### Interior Services (cards with price below)
  - Seat Cleaning
  - Carpet Detailing
  - Dashboard Polish

  **Card Structure**
  - Service name
  - Icon (optional)
  - Price (visible below card)
  - Multi-select capable
  - Selected state highlighted

  **Image placeholders**
  - `[IMAGE: Exterior service cards with price]`
  - `[IMAGE: Interior service cards with price]`

  ---

  ## 6. Pricing Behavior

  - Prices fetched dynamically from **MongoDB pricing collection**
  - Subtotal updates live when services are selected/deselected
  - Backend validates pricing before order confirmation
  - Vehicle type determines price multiplier
  - Error handling:
    - If pricing unavailable → show "Price will be calculated at checkout"
    - Retry button available
    - Services still selectable

  ---

  ## 7. Confirmation

  - Confirm button disabled if no vehicle or services selected
  - On confirmation:
    - Save vehicle + service selection
    - Send payload: `{vehicle_id, service_ids, subtotal}`
    - Navigate to **Circular Action Button Page**

  **Image placeholder**
  - `[IMAGE: Confirmation button and transition]`

  ---

  ## 8. Security & Authentication

  - Pre-auth (current):
    - Pricing validated server-side
    - Service catalog read-only
    - HTTPS required
  - Post-auth (future):
    - User selections and vehicles protected
    - Auth required for saving preferences
    - Optional encryption for stored user data

  ---

  ## 9. Error Handling

  - Pricing data unavailable → graceful degradation, show subtotal placeholder, retry option
  - Service cards fail to load → skeleton loaders, retry, or go back
  - No services → empty state message + support link

  ---

  ## 10. External Dependencies

  - **Pricing data**: MongoDB collection `service_pricing`
  - No external pricing service required
  - API endpoint: `/api/pricing?vehicle_type=<type>`
  - Frontend fetches dynamically

  ---

  ## 11. Expected Service Catalog Size

  - Minimum: 5 services
  - Typical: 15–25 services
  - Maximum supported: 50 services
  - Categorized layout (Exterior / Interior), no pagination needed for current range

  ---

  ## 12. Non-Functional Requirements

  - Performance:
    - Full catalog load < 500ms
    - Live subtotal update ≤ 100ms
  - Accessibility:
    - Minimum touch target: 44px
    - Clear checkbox/radio states

  ---

  ## 13. Images / UI Pla]`

  ---

  ## 14. Notes

  - All services have **unique slug + UUID**
  - Backend is **source of truth** for pricing
  - Future: integrate auth and order/payment system

   use white blue and yellow theme
response_text: |
  Created comprehensive implementation plan for the Service Customization feature including:
  - Technical Context with technologies (TypeScript, Next.js, MongoDB)
  - Constitution compliance verification
  - Project structure with frontend and backend components
  - Research document with design decisions
  - Data model for services, pricing, and vehicle entities
  - Quickstart guide for development setup
  - API contracts for pricing and selection endpoints
  - Agent context updated with new technologies
outcome: |
  Implementation plan successfully created with all required artifacts.
  All constitution requirements verified and design decisions documented.
  Ready for task breakdown and implementation phase.
evaluation: |
  The planning phase successfully addressed all aspects of the service
  customization feature including UI components, API design, data models,
  and architecture decisions. All constitution requirements were verified
  and the white-blue-yellow theme was incorporated as specified.
---
