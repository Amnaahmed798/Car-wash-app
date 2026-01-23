# ADR-001: Sandpiper Car Washing App — Home Page Architecture

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2025-12-19
- **Feature:** Home Page
- **Context:** The Sandpiper Car Washing App requires a home page for service discovery and booking entry. Three key architectural decisions need to be documented: 1) Frontend-only architecture for initial implementation, 2) Static data strategy for content, and 3) Navigation pattern for mobile-first experience.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security?
     2) Alternatives: Multiple viable options considered with tradeoffs?
     3) Scope: Cross-cutting concern (not an isolated detail)?
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

Three interconnected decisions for the home page architecture:

1. **Frontend-Only Architecture**: Build Home Page using Next.js only, no backend or database initially
   - Framework: Next.js 14 (App Router)
   - Styling: Tailwind CSS
   - UI Components: shadcn/ui
   - Carousel: Embla Carousel

2. **Static Data Strategy**: Use TypeScript constants as static data for Home Page components
   - Services: Inside & Outside Wash, Outside Only, Full Interior Detail, Engine Cleaning, Waterless Wash
   - Packages: Promotional bundle offers and discounts
   - Membership Plans: Subscription-based car wash plans with benefits and pricing
   - Banners: Promotional content managed via code updates

3. **Navigation Pattern**: Use fixed bottom navigation with center floating action button (FAB) for booking entry
   - Navigation items: Home, Bookings, Action Button (center FAB), Membership, Profile
   - Behavior: Always visible, active icon highlighted, instant page switching

## Consequences

### Positive

- Fast UI delivery with immediate mobile-first experience
- Simplified initial development with no backend dependencies
- Type-safe static data with excellent TypeScript support
- Ergonomic navigation optimized for thumb-based mobile interaction
- Easy server-side rendering for performance
- Clear separation of concerns with component-based architecture

### Negative

- Content changes require redeployment (for static data approach)
- Future content management will need API integration
- Limited scalability for personalized content
- Potential vendor lock-in to Next.js ecosystem
- May require refactoring when dynamic content is needed

## Alternatives Considered

Alternative Architecture A: Full-stack with backend API and database
- Backend: FastAPI + MongoDB (per project constitution)
- Frontend: Next.js + Tailwind
- Data: Dynamic content from database
- Why rejected: Unnecessary complexity for initial static content, longer delivery time

Alternative Architecture B: Static site generator (e.g., Gatsby, Nuxt.js)
- Framework: Gatsby or similar
- Data: GraphQL from various sources
- Deployment: Static hosting
- Why rejected: Less suitable for application-like experience, less flexibility for future dynamic features

Alternative Navigation C: Top navigation with hamburger menu
- Position: Top of screen
- Items: Collapsed in menu
- Behavior: Menu opens on request
- Why rejected: Less ergonomic for mobile thumb usage, less visible navigation options

## References

- Feature Spec: specs/001-home-page/spec.md
- Implementation Plan: specs/001-home-page/plan.md
- Related ADRs: None
- Evaluator Evidence: history/prompts/001-home-page/