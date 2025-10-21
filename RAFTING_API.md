# Rafting API Endpoints

This document describes the specific endpoints created for the rafting tour booking system.

## Base URL
```
http://localhost:8000/api/v1/rafting/
```

## Available Endpoints

### 1. Get Available Tours
**GET** `/tours/`

Returns all available rafting tours with their next available schedule.

**Response Example:**
```json
{
  "count": 5,
  "tours": [
    {
      "id": 1,
      "title": "Beginner Rapids Adventure",
      "short_description": "Perfect introduction to white water rafting with Class I-II rapids",
      "category": "White Water Rafting",
      "difficulty": "easy",
      "duration_hours": 4,
      "location": "Rio Aventura Canyon",
      "price_adult": 85.00,
      "price_child": 60.00,
      "price_senior": 75.00,
      "main_image": "https://example.com/beginner-rafting.jpg",
      "max_participants": 8,
      "next_available": {
        "schedule_id": 1,
        "date": "2025-10-21",
        "start_time": "09:00:00",
        "available_spots": 6
      }
    }
  ]
}
```

### 2. Check Tour Availability
**GET** `/tours/{tour_id}/availability/?participants={number}`

Check availability for a specific tour in the next 30 days.

**Parameters:**
- `tour_id` (path): ID of the tour
- `participants` (query): Number of participants (default: 1)

**Example:** `/tours/1/availability/?participants=4`

**Response Example:**
```json
{
  "tour_id": 1,
  "tour_title": "Beginner Rapids Adventure",
  "participants_requested": 4,
  "available_schedules": [
    {
      "schedule_id": 1,
      "date": "2025-10-21",
      "start_time": "09:00:00",
      "end_time": "13:00:00",
      "available_spots": 6,
      "price_override": null
    }
  ],
  "total_available_dates": 1
}
```

### 3. Simulate Booking
**POST** `/book/`

Simulate a booking without payment processing.

**Request Body:**
```json
{
  "tour_schedule_id": 1,
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "customer_phone": "+1234567890",
  "adults": 2,
  "children": 1,
  "seniors": 0,
  "special_requests": "First time rafting"
}
```

**Response Example:**
```json
{
  "success": true,
  "message": "Booking simulation successful!",
  "booking_details": {
    "booking_id": "EDM1234ABC567",
    "tour_title": "Beginner Rapids Adventure",
    "date": "2025-10-21",
    "time": "09:00:00",
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "total_participants": 3,
    "status": "pending",
    "pricing": {
      "adults": {
        "count": 2,
        "price_per_person": 85.00,
        "subtotal": 170.00
      },
      "children": {
        "count": 1,
        "price_per_person": 60.00,
        "subtotal": 60.00
      },
      "seniors": {
        "count": 0,
        "price_per_person": 75.00,
        "subtotal": 0.00
      },
      "total_price": 230.00
    },
    "remaining_spots": 3
  }
}
```

### 4. Check Booking Status
**GET** `/booking/{booking_id}/`

Check the status of a booking using the booking ID.

**Example:** `/booking/EDM1234ABC567/`

**Response Example:**
```json
{
  "booking_id": "EDM1234ABC567",
  "tour_title": "Beginner Rapids Adventure",
  "customer_name": "John Doe",
  "date": "2025-10-21",
  "time": "09:00:00",
  "total_participants": 3,
  "total_price": 230.00,
  "status": "pending",
  "created_at": "2025-10-21T15:30:00Z"
}
```

## Error Responses

All endpoints return appropriate HTTP status codes and error messages:

**400 Bad Request Example:**
```json
{
  "error": "Invalid booking data",
  "details": {
    "customer_email": ["Enter a valid email address."]
  }
}
```

**404 Not Found Example:**
```json
{
  "error": "Tour not found"
}
```

## Available Tours

The system currently includes 5 rafting tours:

1. **Beginner Rapids Adventure** (Easy) - $85/adult - 4 hours
2. **Family Fun Float** (Easy) - $65/adult - 3 hours  
3. **Adrenaline Rush - Class IV Rapids** (Extreme) - $150/adult - 6 hours
4. **Two-Day River Expedition** (Moderate) - $320/adult - 2 days
5. **Sunset Rapids Experience** (Moderate) - $95/adult - 3 hours

## Testing the API

You can test these endpoints using:
- Browser (for GET requests)
- Postman
- curl commands
- Frontend application

### Example curl commands:

```bash
# Get available tours
curl http://localhost:8000/api/v1/rafting/tours/

# Check availability
curl http://localhost:8000/api/v1/rafting/tours/1/availability/?participants=2

# Make a booking
curl -X POST http://localhost:8000/api/v1/rafting/book/ \
  -H "Content-Type: application/json" \
  -d '{
    "tour_schedule_id": 1,
    "customer_name": "John Doe", 
    "customer_email": "john@example.com",
    "customer_phone": "+1234567890",
    "adults": 2,
    "children": 0,
    "seniors": 0
  }'
```