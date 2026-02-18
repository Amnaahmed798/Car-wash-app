---
id: 5
title: "Fix duplicate imports and function in AssignWasherModal"
stage: misc
date_iso: 2026-02-11
surface: agent
model: claude-haiku-4-5
feature: washer-dashboard
branch: 003-washer-dashboard
user: misbah
command: query
labels:
  - bug
  - react
  - frontend
  - duplicate-code
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - frontend/components/admin/AssignWasherModal.tsx
tests:
  - None
outcome: success
---

## Prompt

why i am seeing this error on admin dasboard when i click on assign washer ailed to compile
Next.js (14.2.20) is outdated (learn more)
./components/admin/AssignWasherModal.tsx

Error:
  x the name `useEffect` is defined multiple times
    ,-[/home/misbah/projects/car_wash/frontend/components/admin/AssignWasherModal.tsx:1:1]
  1 | 'use client';
  2 |
  3 | import { useState, useEffect, useCallback, useRef } from 'react';
    :                    ^^^^|^^^^
    :                        `-- previous definition of `useEffect` here
  4 | import { motion, AnimatePresence } from 'framer-motion';
  5 | import {
  6 |   Dialog,
  7 |   DialogContent,
  8 |   DialogHeader,
  9 |   DialogTitle,
  10 |   DialogDescription,
  11 | } from '@/components/ui/dialog';
  12 | import { Button } from '@/components/ui/button';
  13 | import { Badge } from '@/components/ui/badge';
  14 | import dynamic from 'next/dynamic';
  15 | import { useEffect, useState } from 'react';
    :          ^^^^|^^^^
    :              `-- `useEffect` redefined here
  16 | import { MapPin, Clock, Navigation, User, CheckCircle2, Package, Search, Wrench } from 'lucide-react';
 17 |
 18 | // Dynamic imports for Leaflet (SSR disabled)
    `----

  x the name `useState` is defined multiple times
    ,-[/home/misbah/projects/car_wash/frontend/components/admin/AssignWasherModal.tsx:1:1]
  1 | 'use client';
  2 |
  3 | import { useState, useEffect, useCallback, useRef } from 'react';
    :          ^^^^|^^^
    :              `-- previous definition of `useState` here
  4 | import { motion, AnimatePresence } from 'framer-motion';
  5 | import {
  6 |   Dialog,
  7 |   DialogContent,
  8 |   DialogHeader,
  9 |   DialogTitle,
  10 |   DialogDescription,
  11 | } from '@/components/ui/dialog';
  12 | import { Button } from '@/components/ui/button';
  13 | import { Badge } from '@/components/ui/badge';
  14 | import dynamic from 'next/dynamic';
  15 | import { useEffect, useState } from 'react';
    :                     ^^^^|^^^
    :                         `-- `useState` redefined here
  16 | import { MapPin, Clock, Navigation, User, CheckCircle2, Package, Search, Wrench } from 'lucide-react';
 17 |
 18 | // Dynamic imports for Leaflet (SSR disabled)
    `----

  x the name `getCustomIcon` is defined multiple times
     ,-[/home/misbah/projects/car_wash/frontend/components/admin/AssignWasherModal.tsx:102:1]
 102 |   }, []);
 103 |
 104 |   // Create custom icon using Leaflet
 105 |   const getCustomIcon = (color: string, isSelected: boolean = false) => {
     :         ^^^^^^|^^^^^^
     :               `-- previous definition of `getCustomIcon` here
 106 |     if (!L.current) return null;
 107 |     const size = isSelected ? 32 : 28;
 108 |     return L.current.divIcon({
 109 |       className: 'custom-marker',
 110 |       html: `<div style="
 111 |         background-color: ${color};
 112 |         width: ${size}px;
 113 |         height: ${size}px;
 114 |         border-radius: 50%;
 115 |         border: 3px solid white;
 116 |         box-shadow: 0 4px 12px rgba(0,0,0,0.3);
 117 |         display: flex;
 118 |         align-items: center;
 119 |         justify-content: center;
 120 |       "></div>`,
 121 |       iconSize: [size, size],
 122 |       iconAnchor: [size / 2, size],
 123 |       popupAnchor: [0, -size],
 124 |     });
 125 |   };
 126 |
 127 |   // Create custom icon using Leaflet
 128 |   const getCustomIcon = (color: string, isSelected: boolean = false) => {
     :         ^^^^^^|^^^^^^
     :               `-- `getCustomIcon` redefined here
 129 |     if (!L.current) return null;
 130 |     const size = isSelected ? 32 : 28;
 131 |     return L.current.divIcon({
      `----

  Import trace for requested module:
./components/admin/AssignWasherModal.tsx
./app/admin/bookings/page.tsx

This error occurred during the build process and can only be dismissed by fixing the error.

## Response

Fixed duplicate import and function definition in `AssignWasherModal.tsx`:

1. **Duplicate React import**: Line 3 and line 15 both imported `useState` and `useEffect` from 'react'. Removed the second import statement (line 15).

2. **Duplicate `getCustomIcon` function**: The function was defined twice (lines 105-125 and 128-148). Removed the second duplicate definition.

The file now compiles successfully.

## Outcome

Successfully resolved build error by removing duplicate imports and function definition. No changes to functionality; the component works as intended.
