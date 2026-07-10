# CSMS API Documentation

## Overview

The CSMS API is a RESTful API built with FastAPI, following OpenAPI 3.0 specification. All endpoints return JSON responses with proper HTTP status codes.

## Base URL

```
Production: https://csms.local/api/v1
Development: http://localhost:8000/api/v1
```

## Authentication

Authentication uses JWT (JSON Web Tokens). Include the token in the `Authorization` header:

```bash
Authorization: Bearer <access_token>
```

## Response Format

All responses follow this format:

```json
{
  "data": { ... },
  "status": 200,
  "message": "Success"
}
```

Error responses:

```json
{
  "error": "ERROR_CODE",
  "message": "Error description",
  "status": 400,
  "details": { ... }
}
```

## Status Codes

- `200 OK`: Successful GET, PUT, PATCH
- `201 Created`: Successful POST
- `204 No Content`: Successful DELETE
- `400 Bad Request`: Invalid input
- `401 Unauthorized`: Missing or invalid token
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `409 Conflict`: Resource conflict
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

## Pagination

Endpoints supporting pagination use query parameters:

```
GET /resource?skip=0&limit=20
```

Response includes pagination metadata:

```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "per_page": 20,
  "pages": 5
}
```

## Endpoints

### Authentication Endpoints

#### Register User

```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890"
}
```

**Response (201 Created):**

```json
{
  "id": 1,
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "role": "guest",
  "is_active": true,
  "is_verified": false,
  "created_at": "2026-07-10T12:00:00Z",
  "updated_at": "2026-07-10T12:00:00Z"
}
```

#### Login

```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response (200 OK):**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

### User Endpoints

#### Get All Users

```http
GET /users?skip=0&limit=20
Authorization: Bearer <token>
```

#### Get User by ID

```http
GET /users/{user_id}
Authorization: Bearer <token>
```

#### Update User

```http
PUT /users/{user_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "first_name": "Jane",
  "last_name": "Smith",
  "phone": "+1987654321"
}
```

### Instructor Endpoints

#### Get All Instructors

```http
GET /instructors?skip=0&limit=20
Authorization: Bearer <token>
```

#### Create Instructor

```http
POST /instructors
Authorization: Bearer <token>
Content-Type: application/json

{
  "user_id": 1,
  "employee_id": "EMP001",
  "department": "Computer Science",
  "specialization": "Software Engineering",
  "qualification": "Ph.D.",
  "bio": "Experienced instructor",
  "max_hours_per_week": 20
}
```

#### Get Instructor by ID

```http
GET /instructors/{instructor_id}
Authorization: Bearer <token>
```

#### Update Instructor

```http
PUT /instructors/{instructor_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "department": "Engineering",
  "max_hours_per_week": 22
}
```

#### Delete Instructor

```http
DELETE /instructors/{instructor_id}
Authorization: Bearer <token>
```

### Program Endpoints

#### Get All Programs

```http
GET /programs?skip=0&limit=20
Authorization: Bearer <token>
```

#### Create Program

```http
POST /programs
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "CS101",
  "name": "Bachelor of Computer Science",
  "description": "4-year degree",
  "department": "Computer Science",
  "duration_years": 4,
  "credits_required": 120
}
```

#### Get Program by ID

```http
GET /programs/{program_id}
Authorization: Bearer <token>
```

#### Update Program

```http
PUT /programs/{program_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "credits_required": 128
}
```

### Course Endpoints

#### Get All Courses

```http
GET /courses?skip=0&limit=20
Authorization: Bearer <token>
```

#### Create Course

```http
POST /courses
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "CS101",
  "title": "Introduction to Programming",
  "description": "Fundamentals of programming",
  "credits": 3,
  "hours_per_week": 3,
  "program_id": 1,
  "is_lab": false
}
```

### Section Endpoints

#### Get All Sections

```http
GET /sections?skip=0&limit=20
Authorization: Bearer <token>
```

#### Create Section

```http
POST /sections
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "CS101-A",
  "name": "Section A",
  "program_id": 1,
  "year_level": 1,
  "capacity": 50
}
```

### Building & Room Endpoints

#### Get All Buildings

```http
GET /buildings?skip=0&limit=20
Authorization: Bearer <token>
```

#### Create Building

```http
POST /buildings
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "BLDG001",
  "name": "Main Building",
  "floors": 5,
  "total_rooms": 50
}
```

#### Get All Rooms

```http
GET /rooms?skip=0&limit=20
Authorization: Bearer <token>
```

#### Create Room

```http
POST /rooms
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "A101",
  "name": "Classroom 101",
  "building_id": 1,
  "floor": 1,
  "capacity": 50,
  "room_type": "classroom",
  "has_projector": true,
  "has_whiteboard": true,
  "has_ac": true,
  "is_lab": false
}
```

### Schedule Endpoints

#### Get All Schedules

```http
GET /schedules?skip=0&limit=20
Authorization: Bearer <token>
```

#### Create Schedule

```http
POST /schedules
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "SCHED001",
  "semester_id": 1,
  "section_id": 1,
  "course_id": 1,
  "instructor_id": 1,
  "room_id": 1,
  "day_of_week": 0,
  "start_time": "09:00",
  "end_time": "10:30",
  "status": "draft"
}
```

#### Generate Schedule (AI)

```http
POST /schedules/generate
Authorization: Bearer <token>
Content-Type: application/json

{
  "semester_id": 1,
  "optimization_strategy": "balanced"
}
```

### Conflict Endpoints

#### Get All Conflicts

```http
GET /conflicts?skip=0&limit=20
Authorization: Bearer <token>
```

#### Detect Conflicts

```http
POST /conflicts/detect
Authorization: Bearer <token>
Content-Type: application/json

{
  "schedule_id": 1
}
```

#### Get AI Resolution Suggestions

```http
GET /conflicts/{conflict_id}/suggestions
Authorization: Bearer <token>
```

### Report Endpoints

#### Teaching Load Report

```http
GET /reports/teaching-load?semester_id=1&format=pdf
Authorization: Bearer <token>
```

#### Room Utilization Report

```http
GET /reports/room-utilization?semester_id=1&format=excel
Authorization: Bearer <token>
```

#### Instructor Schedule Report

```http
GET /reports/instructor-schedule/{instructor_id}?format=pdf
Authorization: Bearer <token>
```

#### Student Timetable Report

```http
GET /reports/student-timetable/{section_id}?format=pdf
Authorization: Bearer <token>
```

### Settings Endpoints

#### Get Settings

```http
GET /settings
Authorization: Bearer <token>
```

#### Update Settings

```http
PUT /settings
Authorization: Bearer <token>
Content-Type: application/json

{
  "working_hours_start": "08:00",
  "working_hours_end": "17:00",
  "lunch_break_start": "12:00",
  "lunch_break_end": "13:00"
}
```

## Error Handling

### Common Errors

#### 400 Bad Request

```json
{
  "error": "VALIDATION_ERROR",
  "message": "Invalid input parameters",
  "status": 400,
  "details": {
    "email": "Invalid email format",
    "password": "Password too weak"
  }
}
```

#### 401 Unauthorized

```json
{
  "error": "UNAUTHORIZED",
  "message": "Invalid or expired token",
  "status": 401
}
```

#### 404 Not Found

```json
{
  "error": "NOT_FOUND",
  "message": "Instructor not found with ID: 999",
  "status": 404
}
```

#### 409 Conflict

```json
{
  "error": "CONFLICT",
  "message": "Schedule conflict detected",
  "status": 409,
  "details": {
    "conflict_type": "instructor_overlap",
    "conflicting_schedule_id": 42
  }
}
```

## Rate Limiting

API has rate limiting to prevent abuse:
- 1000 requests per hour per IP
- 10000 requests per day per user

## Webhooks

Subscribe to events via webhooks:

```http
POST /webhooks
Authorization: Bearer <token>
Content-Type: application/json

{
  "url": "https://your-app.com/webhooks/schedule",
  "events": ["schedule.created", "schedule.updated", "conflict.detected"]
}
```

## SDK Examples

### Python

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

response = requests.post(
    f"{BASE_URL}/auth/login",
    json={"email": "user@example.com", "password": "password"}
)

token = response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

instructors = requests.get(f"{BASE_URL}/instructors", headers=headers)
```

### JavaScript

```javascript
const baseUrl = 'http://localhost:8000/api/v1'

const login = async () => {
  const response = await fetch(`${baseUrl}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email: 'user@example.com',
      password: 'password'
    })
  })
  return response.json()
}
```

## Testing the API

### Using Swagger UI

Navigate to: `http://localhost:8000/docs`

### Using cURL

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password"}'
```

## Versioning

Current API version: **v1**

Endpoints are versioned at `/api/v1/...`. Breaking changes will introduce new versions.

## Support

For API support, contact: `api-support@csms.local`
