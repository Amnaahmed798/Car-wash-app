# Quickstart: Service Customization Feature

## Development Setup

### Prerequisites
- Node.js 18+
- Python 3.11+
- MongoDB 5.0+
- npm/yarn package manager

### Environment Setup

1. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Update .env with your MongoDB connection string
```

2. **Frontend Setup**
```bash
cd frontend
npm install
cp .env.example .env.local
# Update environment variables as needed
```

### Running the Application

1. **Start MongoDB**
```bash
# Using Docker
docker run -d -p 27017:27017 --name carwash-mongo mongo:5.0

# Or start your local MongoDB instance
```

2. **Start Backend Server**
```bash
cd backend
uvicorn src.main:app --reload --port 8000
```

3. **Start Frontend Development Server**
```bash
cd frontend
npm run dev
```

## Key Components

### Frontend Components
- `frontend/app/customize/page.tsx` - Main service customization page
- `frontend/components/service-cards.tsx` - Reusable service selection cards
- `frontend/components/vehicle-selector.tsx` - Vehicle type selection UI
- `frontend/components/pricing-display.tsx` - Dynamic pricing and subtotal display

### Backend Endpoints
- `GET /api/v1/pricing?vehicle_type={type}` - Fetch service pricing
- `POST /api/v1/selection/confirm` - Confirm selections

## API Usage Examples

### Fetch Pricing Data
```javascript
// Get pricing for sedan
const response = await fetch('/api/v1/pricing?vehicle_type=sedan');
const pricingData = await response.json();
```

### Confirm Selections
```javascript
const response = await fetch('/api/v1/selection/confirm', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    vehicleId: 'vehicle_object_id',
    serviceIds: ['service1_object_id', 'service2_object_id'],
    subtotal: 129.99
  })
});
```

## Testing

### Frontend Tests
```bash
# Run all frontend tests
npm test

# Run unit tests
npm run test:unit

# Run component tests
npm run test:components
```

### Backend Tests
```bash
# Run all backend tests
cd backend
pytest

# Run specific test module
pytest tests/unit/services/test_pricing_service.py
```

## Data Initialization

### Sample Service Data
```javascript
// Insert sample services into MongoDB
db.services.insertMany([
  {
    slug: "wheel-cleaning",
    name: "Wheel Cleaning",
    description: "Deep clean wheels and tires",
    category: "exterior",
    icon: "wheel",
    isActive: true
  },
  {
    slug: "steam-wash",
    name: "Steam Wash",
    description: "High-pressure steam cleaning",
    category: "exterior",
    icon: "steam",
    isActive: true
  }
]);
```

### Sample Pricing Data
```javascript
// Insert sample pricing into MongoDB
db.service_pricing.insertMany([
  {
    serviceId: ObjectId("service_object_id"),
    prices: {
      sedan: 899,
      suv: 1099,
      hatchback: 799,
      bike: 499
    },
    createdAt: new Date(),
    updatedAt: new Date()
  }
]);
```

## Theme Configuration

### Tailwind CSS Configuration
The application uses a white-blue-yellow theme as specified in the constitution:

- Primary Color (Dark Blue): `#1e3a8a`
- Background: White (`#ffffff`)
- Button Color (Yellow): `#f59e0b`
- Button Hover: Dark Blue (`#1e3a8a`)

### Component Styling
All components should follow the theme guidelines:
- Use `bg-yellow-500` for primary buttons
- Use `bg-blue-900` for button hover states
- Use `text-blue-900` for primary text
- Maintain 44px minimum touch targets for accessibility

## Troubleshooting

### Common Issues

1. **Pricing data not loading**
   - Verify MongoDB connection
   - Check that service_pricing collection has data
   - Ensure vehicle_type parameter is correctly passed

2. **Service cards not displaying**
   - Verify services collection has active services
   - Check that frontend can reach backend API
   - Confirm CORS settings allow frontend domain

3. **Subtotal not updating**
   - Verify React state management is working
   - Check that pricing calculations are correct
   - Ensure event handlers are properly attached