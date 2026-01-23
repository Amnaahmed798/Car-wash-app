# Data Model: Sandpiper Car Washing App Home Page

## Service Entity
- **name**: string (e.g., "Inside & Outside Wash", "Outside Only", "Full Interior Detail", "Engine Cleaning", "Waterless Wash")
- **description**: string (brief description of the service)
- **icon**: string (icon identifier or path)
- **category**: string (e.g., "exterior", "interior", "eco-friendly")
- **basePrice**: number (base price for the service)
- **isSelected**: boolean (for tracking user selection state)

## Package Entity
- **id**: string (unique identifier)
- **title**: string (package name)
- **description**: string (brief description of the package)
- **benefits**: string[] (list of benefits included)
- **price**: number (package price)
- **duration**: string (e.g., "monthly", "quarterly", "annual")
- **icon**: string (icon identifier or path)

## Membership Plan Entity
- **id**: string (unique identifier)
- **planName**: string (name of the membership plan)
- **benefits**: string[] (list of membership benefits)
- **price**: number (membership price)
- **billingCycle**: string (e.g., "monthly", "annual")
- **features**: string[] (list of features included in the plan)

## Banner Entity
- **id**: string (unique identifier)
- **title**: string (headline for the banner)
- **subtitle**: string (optional subtitle)
- **imageUrl**: string (path to banner image)
- **ctaText**: string (call-to-action text)
- **ctaLink**: string (destination link)
- **isActive**: boolean (whether the banner is currently active)
- **order**: number (display order in carousel)

## Navigation Item Entity
- **id**: string (unique identifier)
- **icon**: string (icon identifier or path)
- **label**: string (display label)
- **route**: string (navigation route)
- **isActive**: boolean (whether this is the current page)