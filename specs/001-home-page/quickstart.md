# Quickstart Guide: Sandpiper Car Washing App Home Page

## Prerequisites
- Node.js 18+
- npm or yarn package manager
- Next.js 14+ with App Router
- Tailwind CSS configured
- shadcn/ui components installed

## Setup Instructions

### 1. Install Dependencies
```bash
npm install next@latest react@latest react-dom@latest
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
npm install @radix-ui/react-icons lucide-react class-variance-authority clsx tailwind-merge embla-carousel-react
```

### 2. Configure Tailwind CSS
Update `tailwind.config.js` with:
```js
/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: ["class"],
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#1E3A8A', // Dark Blue
          dark: '#1E3A8A',
        },
        secondary: {
          DEFAULT: '#FCD34D', // Yellow
          dark: '#FCD34D',
        },
        background: '#FFFFFF', // White
      },
      borderRadius: {
        lg: 'var(--radius)',
        md: 'calc(var(--radius) - 2px)',
        sm: 'calc(var(--radius) - 4px)',
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
}
```

### 3. Set up shadcn/ui
Follow the shadcn/ui installation guide to set up the component library in your project.

### 4. Create Directory Structure
```
app/
├── components/
│   ├── home/
│   │   ├── banner-carousel.tsx
│   │   ├── service-cards.tsx
│   │   ├── package-slider.tsx
│   │   ├── membership-slider.tsx
│   │   └── bottom-navigation.tsx
│   └── ui/
│       └── [shadcn components]
└── home/
    └── page.tsx
```

## Component Implementation

### Home Page Structure
The home page will be implemented as a server component with client components for interactive elements:

1. **Banner Carousel** - Server component with client carousel logic
2. **Service Cards** - Static display of 4 core services
3. **Waterless Wash Highlight** - Special service promotion
4. **Package Slider** - Horizontal scrollable package cards
5. **Membership Slider** - Horizontal scrollable membership cards
6. **Bottom Navigation** - Fixed navigation with center FAB

### Color Theme Implementation
- Primary color: Dark Blue (`#1E3A8A`)
- Background: White (`#FFFFFF`)
- Buttons: Yellow (`#FCD34D`)
- Button hover: Dark Blue (`#1E3A8A`)

## Running the Application
```bash
npm run dev
```
The home page will be accessible at `http://localhost:3000`.

## Key Features
- Mobile-first responsive design
- Fast loading (target < 2s)
- Booking in ≤2 taps from home page
- Accessible navigation and controls
- Performance optimized for 3G connections