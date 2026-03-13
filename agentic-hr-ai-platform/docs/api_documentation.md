# Agentic HR AI Platform — API Documentation

**Base URL:** `http://localhost:8000/api`  
**Interactive Docs:** `http://localhost:8000/docs`  
**Auth:** Bearer JWT token in `Authorization` header

---

## 🤖 Chatbot API

### POST `/chatbot/message`
Send a message to the AI HR assistant.

**Request Body:**
```json
{
  "session_id": "sess-abc123",
  "message": "How many leave days do I have?",
  "employee_id": 1,
  "history": [
    { "role": "user", "content": "Hi" },
    { "role": "assistant", "content": "Hello! How can I help?" }
  ]
}
```

**Response:**
```json
{
  "session_id": "sess-abc123",
  "reply": "You have 14 days of annual leave remaining.",
  "intent": "leave_balance",
  "action": { "annual_balance": 14, "sick_balance": 8 }
}
```

**Supported Intents:**
| Intent | Description |
|---|---|
| `leave_request` | Apply for leave |
| `leave_balance` | Check remaining leave |
| `policy_query` | Ask about HR policies |
| `onboarding` | Onboarding guidance |
| `general_faq` | General HR questions |
| `escalate` | Escalate to human HR |

---

### POST `/chatbot/session`
Create a new chat session.

**Response:**
```json
{ "session_id": "sess-x9f2a3b1" }
```

---

## 👥 Employee API

### GET `/employees/`
List all active employees.

**Query Params:** `skip` (default 0), `limit` (default 50)

**Response:** Array of employee objects.

---

### GET `/employees/{employee_id}`
Get a single employee by ID (e.g. `EMP-001001`).

---

### POST `/employees/`
Create a new employee record.

**Request Body:**
```json
{
  "first_name": "Ananya",
  "last_name": "Nair",
  "email": "ananya.nair@company.com",
  "department": "Marketing",
  "job_title": "Marketing Executive"
}
```

---

### PATCH `/employees/{employee_id}`
Update employee details.

---

### DELETE `/employees/{employee_id}`
Soft-deactivate an employee (sets `is_active=false`, `status=terminated`).

---

## 🏖️ Leave API

### POST `/leave/request`
Submit a new leave request.

**Request Body:**
```json
{
  "employee_id": 1,
  "leave_type": "annual",
  "start_date": "2025-03-20T00:00:00",
  "end_date":   "2025-03-22T00:00:00",
  "reason": "Family vacation"
}
```

**Response:**
```json
{
  "id": 1,
  "request_id": "LVR-12345678",
  "employee_id": 1,
  "leave_type": "annual",
  "days_requested": 3.0,
  "status": "pending",
  "created_at": "2025-03-13T10:00:00"
}
```

---

### GET `/leave/employee/{employee_id}`
Get all leave requests for an employee.

---

### GET `/leave/pending`
Get all pending leave requests (HR manager view).

---

### PATCH `/leave/{request_id}/approve`
Approve or reject a leave request (**Human-in-the-loop**).

**Request Body:**
```json
{
  "approved": true,
  "approver_id": 2,
  "rejection_reason": null
}
```

---

### DELETE `/leave/{request_id}/cancel`
Cancel a pending leave request.

---

## 🚀 Onboarding API

### POST `/onboarding/{employee_id}/start`
Kick off onboarding for a new employee. Creates 10 default tasks and sends welcome email.

**Response:**
```json
{
  "message": "Onboarding started for Ananya Nair",
  "employee_id": "EMP-001003",
  "tasks_created": 10
}
```

---

### GET `/onboarding/{employee_id}/tasks`
Get onboarding task list and progress.

**Response:**
```json
{
  "total_tasks": 10,
  "completed_tasks": 3,
  "progress_percentage": 30,
  "tasks": [...]
}
```

---

### PATCH `/onboarding/{employee_id}/tasks/{task_id}/complete`
Mark an onboarding task as completed.

---

## ❤️ Health

### GET `/health`
```json
{ "status": "healthy", "env": "development" }
```

---

## 🔐 Error Responses

All errors follow this format:
```json
{ "detail": "Human-readable error message" }
```

| Status | Meaning |
|---|---|
| 400 | Bad request / validation error |
| 401 | Unauthorized |
| 404 | Resource not found |
| 422 | Unprocessable entity |
| 500 | Internal server error |
