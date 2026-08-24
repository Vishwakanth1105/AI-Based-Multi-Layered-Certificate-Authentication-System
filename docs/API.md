# CredBuddy API Documentation

Base URL: `http://localhost:8000`

## Authentication

All endpoints (except `/auth/register` and `/auth/login`) require a JWT Bearer token in the Authorization header:

```
Authorization: Bearer <your_token>
```

---

## Authentication Endpoints

### Register User
**POST** `/auth/register`

Register a new recruiter account. The role is assigned server-side (always
`recruiter`); admin accounts are provisioned via `python -m scripts.create_admin`.

**Request Body:**
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**Response:** `201 Created`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": {
    "user_id": "uuid",
    "email": "john@example.com",
    "name": "John Doe",
    "role": "recruiter",
    "verified": false,
    "created_at": "2024-01-01T00:00:00"
  }
}
```

### Login
**POST** `/auth/login`

Authenticate and receive JWT token.

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "SecurePass123"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user": { ... }
}
```

### Get Current User
**GET** `/auth/me`

Get authenticated user information.

**Response:** `200 OK`
```json
{
  "user_id": "uuid",
  "email": "john@example.com",
  "name": "John Doe",
  "role": "recruiter",
  "verified": true,
  "created_at": "2024-01-01T00:00:00"
}
```

---

## Certificate Endpoints

### Upload Certificate
**POST** `/certificates/upload`

Upload a certificate file (PDF, JPG, PNG).

**Request:** `multipart/form-data`
- `file`: Certificate file (max 10MB)

**Response:** `201 Created`
```json
{
  "certificate_id": "uuid",
  "user_id": "uuid",
  "file_name": "certificate.pdf",
  "status": "uploaded",
  "upload_date": "2024-01-01T00:00:00",
  "message": "Certificate uploaded successfully"
}
```

### List Certificates
**GET** `/certificates/`

Get all certificates for the authenticated user.

**Response:** `200 OK`
```json
[
  {
    "certificate_id": "uuid",
    "user_id": "uuid",
    "file_name": "certificate.pdf",
    "status": "verified",
    "upload_date": "2024-01-01T00:00:00"
  }
]
```

### Get Certificate
**GET** `/certificates/{certificate_id}`

Get specific certificate details.

**Response:** `200 OK`

### Delete Certificate
**DELETE** `/certificates/{certificate_id}`

Delete a certificate and its associated files.

**Response:** `200 OK`
```json
{
  "message": "Certificate deleted successfully"
}
```

---

## Verification Endpoints

### Verify Certificate
**POST** `/verify/`

Run AI verification on an uploaded certificate.

**Request Body:**
```json
{
  "certificate_id": "uuid"
}
```

**Response:** `200 OK`
```json
{
  "report_id": "uuid",
  "certificate_id": "uuid",
  "result": "Authentic",
  "explanation": "Detailed AI analysis...",
  "confidence_score": 0.92,
  "message": "Certificate verification completed successfully"
}
```

**Possible Results:**
- `Authentic`: Certificate appears genuine
- `Suspicious`: Some anomalies detected, manual review recommended
- `Tampered`: Strong evidence of forgery

---

## Reports Endpoints

### Get Report
**GET** `/reports/{report_id}`

Get verification report by report ID.

**Response:** `200 OK`
```json
{
  "report_id": "uuid",
  "certificate_id": "uuid",
  "result": "Authentic",
  "explanation": "Full AI analysis with recommendations...",
  "confidence_score": 0.92,
  "extracted_data": "{\"name\": \"John Doe\", ...}",
  "created_at": "2024-01-01T00:00:00"
}
```

### Get Report by Certificate
**GET** `/reports/certificate/{certificate_id}`

Get verification report for a specific certificate.

### List All Reports
**GET** `/reports/`

Get all reports for the authenticated user's certificates.

---

## Admin Endpoints

*Requires admin role*

### List Users
**GET** `/admin/users`

Get all registered users.

**Response:** `200 OK`
```json
[
  {
    "user_id": "uuid",
    "email": "user@example.com",
    "name": "User Name",
    "role": "recruiter",
    "verified": true,
    "created_at": "2024-01-01T00:00:00"
  }
]
```

### Get Audit Logs
**GET** `/admin/logs?limit=100`

Get system audit logs.

**Response:** `200 OK`
```json
[
  {
    "log_id": "uuid",
    "user_id": "uuid",
    "user_name": "John Doe",
    "user_email": "john@example.com",
    "action": "User logged in successfully",
    "timestamp": "2024-01-01T00:00:00",
    "ip_address": "192.168.1.1",
    "user_agent": "Mozilla/5.0..."
  }
]
```

### Get Dashboard Statistics
**GET** `/admin/stats`

Get system-wide statistics.

**Response:** `200 OK`
```json
{
  "total_users": 45,
  "total_certificates": 128,
  "total_verifications": 115,
  "authentic_count": 98,
  "tampered_count": 12,
  "suspicious_count": 5,
  "recent_activity_count": 23
}
```

### Delete User
**DELETE** `/admin/users/{user_id}`

Delete a user account.

**Response:** `200 OK`

### Verify User
**PATCH** `/admin/users/{user_id}/verify`

Manually verify a user's email.

**Response:** `200 OK`

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid input data"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden
```json
{
  "detail": "Admin privileges required"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

Currently no rate limiting is implemented. For production, consider implementing:
- 100 requests/minute for authenticated users
- 20 requests/minute for unauthenticated users

---

## WebSocket Support

Not currently implemented. Future versions may include real-time verification status updates.

---

## Pagination

For endpoints returning lists, pagination can be added:
- `?skip=0&limit=20` (to be implemented)

---

## Interactive API Documentation

Visit `http://localhost:8000/docs` for Swagger UI
Visit `http://localhost:8000/redoc` for ReDoc
