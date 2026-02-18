---
id: 8
title: "Fix UserStatus Import Error in Booking Assignment"
stage: "general"
date_iso: "2026-02-03"
surface: "agent"
model: "claude-sonnet-4-5-20250929"
feature: "none"
branch: "003-washer-dashboard"
user: "misbah"
command: "fix UserStatus import error in booking assignment"
labels: ["backend", "api", "bookings", "assignment", "error"]
spec: null
ticket: null
adr: null
pr: null
files_yaml:
  - "/home/misbah/projects/car_wash/backend/src/api/v1/bookings.py"
tests_yaml: []
prompt_text: |
  User encountered an error when trying to assign bookings to washers: "Error: Failed to assign booking to washers: name 'UserStatus' is not defined". This occurred because UserStatus enum was not imported in the bookings.py file but was being referenced in the assign_booking_to_washers function.
response_text: |
  Fixed the import statement in bookings.py by adding UserStatus to the import list from auth_models. The issue was on line 5 of the bookings.py file where UserStatus was not included in the import statement, but the assign_booking_to_washers function (line 789) was referencing UserStatus.APPROVED to validate washer approval status.

  The fix ensures that when assigning bookings to washers, the backend can properly validate that washers have the APPROVED status before allowing assignment.
outcome: "Booking assignment to washers now works correctly without the 'UserStatus not defined' error"
evaluation: "The assign booking to washers functionality should work as expected now that the UserStatus enum is properly imported"
---

## Fix UserStatus Import Error in Booking Assignment

### Overview
Fixed an import error that was preventing booking assignments to washers.

### Root Cause
The error "name 'UserStatus' is not defined" occurred because the `UserStatus` enum was not imported in the bookings.py file, but the `assign_booking_to_washers` function was referencing `UserStatus.APPROVED` to validate washer approval status.

### Solution
Updated the import statement on line 5 of `/home/misbah/projects/car_wash/backend/src/api/v1/bookings.py` to include `UserStatus` in the import list from `auth_models`.

### Result
The booking assignment functionality now works correctly, as the backend can properly validate washer status before assignment.