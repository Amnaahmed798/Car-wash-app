# Data Model: Service Customization

## Service Entity
**Collection**: `services`

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| `_id` | ObjectId | Required | System UUID for internal identification |
| `slug` | String | Required, Unique | Human-readable identifier for domain use |
| `name` | String | Required, Max 100 chars | Display name of the service |
| `description` | String | Optional, Max 500 chars | Brief description of the service |
| `category` | String | Required, Enum: "exterior", "interior" | Service classification |
| `icon` | String | Optional | Icon identifier or path |
| `isActive` | Boolean | Required, Default: true | Whether service is available |

## Pricing Entity
**Collection**: `service_pricing`

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| `_id` | ObjectId | Required | Unique identifier |
| `serviceId` | ObjectId | Required, Ref: services | Reference to service |
| `prices` | Object | Required | Vehicle type pricing map |
| `prices.sedan` | Number | Required, Positive | Price for sedan vehicles |
| `prices.suv` | Number | Required, Positive | Price for SUV vehicles |
| `prices.hatchback` | Number | Required, Positive | Price for hatchback vehicles |
| `prices.bike` | Number | Required, Positive | Price for bike vehicles |
| `createdAt` | Date | Required | Record creation timestamp |
| `updatedAt` | Date | Required | Last update timestamp |

## Vehicle Entity
**Collection**: `vehicles` (Future use, referenced in requirements)

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| `_id` | ObjectId | Required | Unique identifier |
| `type` | String | Required, Enum: "sedan", "suv", "hatchback", "bike" | Vehicle type |
| `number` | String | Required, Alphanumeric, Max 10 chars | Vehicle registration number |
| `model` | String | Required, Max 30 chars | Vehicle model |
| `userId` | ObjectId | Optional, Ref: users | Reference to user (future) |

## Service Selection (Frontend State)
**Type**: Client-side state management

| Field | Type | Validation | Description |
|-------|------|------------|-------------|
| `selectedServices` | Array[ObjectId] | Required | List of selected service IDs |
| `selectedVehicleType` | String | Required | Current vehicle type for pricing |
| `subtotal` | Number | Required, Positive | Calculated subtotal |
| `selectionTimestamp` | Date | Optional | When selection was made |

## API Endpoints

### GET /api/pricing
**Purpose**: Fetch pricing data for all services based on vehicle type
**Query Params**: `vehicle_type` (required, enum: sedan, suv, hatchback, bike)
**Response**:
```json
{
  "status": "success",
  "data": [
    {
      "serviceId": "ObjectId",
      "serviceName": "string",
      "price": "number",
      "category": "string"
    }
  ]
}
```

### POST /api/selection/confirm
**Purpose**: Confirm service selections and prepare for next step
**Request Body**:
```json
{
  "vehicleId": "ObjectId",
  "serviceIds": ["ObjectId"],
  "subtotal": "number"
}
```
**Response**:
```json
{
  "status": "success",
  "data": {
    "confirmationId": "string",
    "nextStepUrl": "string"
  }
}
```

## Validation Rules

### Service Entity
- Name must be unique per category
- Price values must be positive numbers
- Required fields cannot be empty
- Category must be one of the allowed values

### Pricing Entity
- Each vehicle type price must be positive
- Service reference must exist in services collection
- Price data must exist for all vehicle types

### Service Selection
- At least one service must be selected for confirmation
- Vehicle type must be valid
- Subtotal must match calculated value from selected services