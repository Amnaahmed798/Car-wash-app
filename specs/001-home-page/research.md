# Research Summary: Sandpiper Car Washing App Home Page

## Decision: FAB Implementation Approach
**Rationale**: Using shadcn/ui Button component with custom positioning for consistency with design system
**Alternatives considered**:
- Material UI FAB - Would add unnecessary dependency
- Custom CSS only - Less maintainable than using component library

## Decision: Carousel Implementation Approach
**Rationale**: Using Embla Carousel with shadcn/ui for accessibility and performance
**Alternatives considered**:
- Swiper.js - More features but larger bundle size
- Framer Motion - Good animations but less carousel-specific features
- Custom implementation - Would require more development time

## Decision: Data Management
**Rationale**: Static TypeScript data as specified in requirements
**Alternatives considered**:
- JSON files - Less type safety than TypeScript
- API calls - Unnecessary complexity for static content
- Client-side state - Not needed for static home page content

## Decision: Rendering Strategy
**Rationale**: Server Components for initial render + Client Components for interactivity as specified
**Alternatives considered**:
- All Client Components - Would hurt performance
- All Server Components - Would limit interactivity options

## Mobile FAB Best Practices
- Primary action emphasis with center positioning
- Touch target size: 48x48 pixels minimum
- Safe area consideration for device notches
- Proper ARIA labeling for accessibility
- Shadow depth for visual prominence

## Carousel UX Patterns
- Auto-scroll timing: 5-7 seconds per slide
- Pause on user interaction
- Dot indicators for position awareness
- Swipe gesture support for manual navigation
- Maximum 3-5 slides to avoid overwhelming users

## Performance Considerations
- Lazy loading for carousel images
- Responsive images with appropriate sizes
- WebP format support for better compression
- Virtualization to reduce memory footprint
- Intersection Observer for efficient loading

## Accessibility Requirements
- WCAG 2.1 AA compliance for all components
- Keyboard navigation support
- Screen reader compatibility
- Reduced motion preference respect
- Proper contrast ratios (4.5:1 minimum)