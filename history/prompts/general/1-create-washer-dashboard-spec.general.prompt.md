---
id: 1
title: Create Washer Dashboard Specification
stage: general
date: 2026-01-23
model: sonnet
surface: agent
feature: none
branch: main
labels: ["specification", "washer-dashboard", "ux-design"]
command: "/sp.specify"
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - /home/misbah/projects/car_wash/backend/specs/001-washer-dashboard/spec.md
  - /home/misbah/projects/car_wash/backend/specs/001-washer-dashboard/checklists/requirements.md
tests: []
outcome: Created comprehensive specification for washer dashboard feature
evaluation: Specification addresses all requirements from user input
---

# Create Washer Dashboard Specification

## User Input

The current washer dashboard experience is not appropriate for a real-world application. Bookings temporarily appear and disappear once a washer joins, causing confusion, loss of trust, and poor usability.

A professional washer system must provide persistent visibility, clear earnings tracking, and structured navigation, similar to real gig-worker dashboards (Uber, Careem, DoorDash).

2️⃣ Objective

Design and implement a production-grade Washer Dashboard with:

Persistent booking management

Transparent earnings and salary-style tracking

Profile and availability management

Sidebar-based navigation with hamburger menu

Clean UX aligned with real washer workflows

3️⃣ Global Layout & Navigation
Sidebar Navigation (Hamburger Menu)

Collapsible sidebar with hamburger icon

Sidebar must be accessible on all washer dashboard pages

Responsive behavior for mobile and tablet

Sidebar Items:

Dashboard Overview

My Bookings

Earnings

Profile

Logout

4️⃣ Dashboard Overview
Purpose

Provide a quick snapshot of washer activity and income.

Components:

Summary Cards:

Total Bookings

Active Bookings

Completed Bookings

Total Earnings (Lifetime)

Availability Status:

Toggle: Online / Offline

Quick indicators:

Pending bookings count

Pending earnings amount

5️⃣ My Bookings (Core Feature)
Key Principle: Bookings must never disappear
Booking States:

Pending

Accepted

In Progress

Completed

Cancelled

Booking Card Details:

Booking ID

Customer name

Car details

Service type

Date & time

Status badge

Actions:

Accept / Reject booking

Start service

Mark as completed

Behavior Rules:

Bookings remain visible across all states

Status updates do not remove bookings from the list

Bookings persist across reloads and sessions

6️⃣ Earnings Section (Professional Salary System)
6.1 Earnings Overview

Display summary cards:

Total Earnings (Lifetime)

Current Month Earnings

Pending Earnings

Received / Paid Earnings

Currency formatting must be consistent and clear.

6.2 Earnings Breakdown Filters

Allow switching between:

Daily

Weekly

Monthly

Each filter dynamically updates displayed earnings.

6.3 Monthly Salary View (Critical Feature)

Earnings must feel like monthly salary, not raw transactions.

For each month show:

Month & Year (e.g., January 2026)

Total earnings

Amount Received

Amount Pending

Payment status badge:

Paid

Partially Paid

Pending

This section represents salary history.

6.4 Booking-Level Earnings

Each completed booking contributes to earnings.

Expandable breakdown shows:

Booking ID

Service performed

Completion date

Amount earned

Payment status (Pending / Paid)

6.5 Earnings Logic

Completed booking → Pending earnings

Payment processed → Move to Received

Earnings data must never be deleted

Full financial history retained

7️⃣ Profile Management
Washer Profile Includes:

Full name

Email

Phone number

Profile picture (optional)

Vehicle & service details

Controls:

Edit profile details

Availability toggle (Online / Offline)

8️⃣ UX & Reliability Principles

No disappearing data

Clear status labels everywhere

Immediate feedback on actions

Mobile-friendly sidebar behavior

Predictable, trust-building UI

Designed to resemble real gig-worker dashboards

9️⃣ Technical Expectations

Clean architecture

Clear separation of UI, state, and business logic

Backend-driven booking and earnings state

Scalable for future features (ratings, payouts, invoices)

No breaking changes unless required for correctness

10️⃣ Success Criteria

Washer always sees bookings and earnings

Earnings feel like real income/salary

Navigation is intuitive and persistent

Dashboard is hackathon-ready and production-realistic

Judges can clearly understand washer workflow

If you want next, I can:

## Response

Created a comprehensive specification document for the washer dashboard feature that addresses all requirements. The specification includes:

- Detailed functional requirements for global layout, dashboard overview, bookings management, earnings tracking, and profile management
- Non-functional requirements for user experience, performance, and reliability
- User scenarios covering daily workflows, earnings tracking, and profile management
- Clear success criteria with both quantitative metrics and qualitative measures
- Proper validation through a checklist to ensure specification quality

The specification was created at /home/misbah/projects/car_wash/backend/specs/001-washer-dashboard/spec.md with supporting checklist at /home/misbah/projects/car_wash/backend/specs/001-washer-dashboard/checklists/requirements.md.