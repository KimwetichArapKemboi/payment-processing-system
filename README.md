# Payment Processing System

A Python-based payment processing simulation built with FastAPI and SQLite. This project demonstrates backend engineering concepts including REST API development, transaction management, idempotency, data validation, concurrency handling, and automated testing.

## Features

- **REST API:** Create, retrieve, and update payment records.
- **Idempotency:** Prevent duplicate payment creation when a request is retried with the same idempotency key.
- **Request validation:** Validate payment IDs, user IDs, and payment amounts using Pydantic.
- **Transaction management:** Use SQLite transactions with commit and rollback handling.
- **Concurrency handling:** Protect shared database operations using thread synchronization.
- **Error handling:** Return appropriate HTTP responses for conflicts and missing payments.
- **Payment history:** Retrieve payment records through the API.
- **Frontend dashboard:** Create payments, search records, filter by status, and view payment statistics.
- **Automated tests:** Test API endpoints, repository operations, service logic, and concurrency scenarios.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | SQLite |
| Validation | Pydantic |
| Frontend | HTML, CSS, JavaScript |
| API testing | FastAPI TestClient, HTTPX |
| Testing | Python unittest |
| Server | Uvicorn |

## Architecture

The application separates responsibilities into different modules:

- `main.py`: API routes, request validation, dependency injection, and exception handlers.
- `service.py`: Payment business logic and idempotency handling.
- `repository.py`: Database operations and transaction management.
- `payment.py`: Payment model and database conversion.
- `exceptions.py`: Custom application exceptions.
- `frontend/`: Browser-based payment dashboard.
- `test_*.py`: Automated tests.
- `demo_idempotency.py`: Demonstration of idempotent payment requests.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API health check |
| POST | `/payments` | Create a payment |
| GET | `/payments` | Retrieve all payments |
| GET | `/payments/{payment_id}` | Retrieve one payment |
| PATCH | `/payments/{payment_id}/success` | Mark payment successful |
| PATCH | `/payments/{payment_id}/failure` | Mark payment failed |

### Idempotency

The payment creation endpoint accepts an `Idempotency-Key` HTTP header.

The system demonstrates two important behaviours:

1. Repeating a request with the same key and identical data returns the original payment.
2. Reusing the same key with different request data results in a conflict response.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/KimwetichArapKemboi
cd Payment_system
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements-lock.txt
```

### 4. Start the API

```bash
uvicorn main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### 5. Run automated tests

```bash
python -m unittest discover
```

## Project Testing

Latest local test result:

**31 tests passed, 0 failures, 0 errors.**

The test suite covers API behaviour, payment services, repository operations, and concurrency scenarios.

## Current Scope and Limitations

This is an educational payment processing simulation.

- It does not process actual financial transactions.
- It is not integrated with a payment provider.
- SQLite is currently used for persistence.
- Production deployment requires additional security, database durability, configuration, and operational hardening.

## Screenshots

### Payment Dashboard
![Payment Dashboard](screenshots/dashboard-overview.webp)

### Transaction History
![Transaction History](screenshots/transaction-history.webp)

*Screenshots show the local demonstration interface using sample payment records.*

## Learning Objectives

This project explores practical backend engineering concepts:

- Designing RESTful APIs.
- Separating business logic from database operations.
- Implementing idempotent operations.
- Managing database transactions.
- Handling concurrent requests.
- Writing automated tests.
- Connecting a JavaScript frontend to a Python backend.

---

**Author:** Tonny Kemboi

**Project:** Payment Processing System