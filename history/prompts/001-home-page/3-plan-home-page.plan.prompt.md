---
id: 3
title: Plan Home Page
stage: plan
date: 2025-12-19
surface: agent
model: claude-sonnet-4-5-20250929
feature: home-page
branch: 001-home-page
user: misbah
command: sp.plan
labels: ["plan","home-page","ui","nextjs"]
links:
  spec: specs/001-home-page/spec.md
  plan: specs/001-home-page/plan.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-home-page/plan.md
 - specs/001-home-page/research.md
 - specs/001-home-page/data-model.md
 - specs/001-home-page/quickstart.md
 - specs/001-home-page/contracts/home-api.yaml
tests:
 - none
---

## Prompt

```text
Home Page (Next.js Only)

## Objective
Build a fast, mobile-first Home Page UI for service discovery and booking entry using Next.js only.

---

## Architecture Sketch
- Next.js (App Router)
- Tailwind CSS
- shadcn/ui
- Static TypeScript data
- Server Components + small Client Components

---

## Section Structure
1. Fixed Bottom Navigation (FAB center)
2. Banner / Carousel
3. Service Cards (Round Grid)
4. Waterless Wash Highlight
5. Packages Slider
6. Membership Slider

---

## Research Approach
- Research-concurrent
- Review mobile FAB & carousel UX
- Reference Next.js + shadcn/ui patterns

---

## Phases
- **Research:** UX patterns, layout benchmarks
- **Foundation:** Layout, theme, static data
- **Analysis:** Tap count, responsiveness
- **Synthesis:** Optimize & polish UI

---

## Decisions Needing Documentation
- Data: Static TS vs JSON → **TS**
- Rendering: Server vs Client → **Server-first**
- Navigation: Bottom vs Top → **Bottom**

---

## Testing Strategy
- Loads < 2s
- Booking in ≤2 taps
- All cards clickable
- No layout shift

---

## Quality Validation
- Lighthouse ≥ 85
- Mobile usability pass

---

## Deliverables
- Home UI components
- Static data layer
- Navigation logic
```

## Response snapshot

Completed the implementation plan for the Sandpiper Car Washing App Home Page feature. The planning phase included:

1. Research phase: Investigated mobile FAB and carousel UX patterns, creating research.md with best practices
2. Data modeling: Created data-model.md with entities for services, packages, membership plans, banners, and navigation items
3. Architecture planning: Developed the implementation plan in plan.md with technical context and structure
4. Documentation: Created quickstart.md with setup instructions and contracts/home-api.yaml for API specifications

The plan follows the specified architecture using Next.js (App Router), Tailwind CSS, shadcn/ui, with static TypeScript data and a server-first rendering approach. All constitutional principles were verified and passed the constitution check.

Key decisions documented:
- Data: Static TypeScript (as specified)
- Rendering: Server Components with small Client Components (as specified)
- Navigation: Bottom navigation with center FAB (as specified)

## Outcome

- ✅ Impact: Complete implementation plan with research, data models, and architecture
- 🧪 Tests: none
- 📁 Files: Created plan.md, research.md, data-model.md, quickstart.md, contracts/home-api.yaml
- 🔁 Next prompts: Ready for task generation (/sp.tasks)
- 🧠 Reflection: The plan comprehensively covers all aspects of the home page implementation with clear structure and adherence to constitutional principles.

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Generate implementation tasks