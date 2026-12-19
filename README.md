# Evently — Event Ticket Booking Platform

A full-stack event discovery and ticket booking application built with **FastAPI, PostgreSQL, SQLAlchemy, React, and Tailwind CSS**.

Evently allows users to discover upcoming events, search and filter listings, reserve tickets, complete simulated checkout, and manage their bookings. Administrators can manage events, categories, and ticket inventory through a protected dashboard.

## Features

### User Features
- User registration and JWT-based login.
- Browse upcoming events.
- Search and filter events by name, venue, category, date, and ticket price.
- Reserve multiple tickets based on available inventory.
- Simulated checkout and payment processing.
- View personal booking history.
- Cancel eligible bookings.
- Automatic seat restoration after successful cancellation.

### Admin Features
- Create, update, and delete events.
- Manage event categories.
- Add seats to existing events.
- Manage event inventory through a protected dashboard.

### Backend and Reliability
- RESTful API using FastAPI.
- PostgreSQL database with SQLAlchemy ORM.
- Alembic database migrations.
- Password hashing and JWT authentication.
- Role-based access control.
- Transaction-safe booking and checkout operations.
- Idempotency protection for booking and checkout requests.
- Database constraints for data integrity.
- Concurrency tests to verify inventory handling and prevent overselling.

### Payment Flow
Evently currently uses a **mock payment system** for demonstration purposes.

- Checkout creates a pending booking and payment.
- Successful simulated payment confirms the booking.
- Failed simulated payment cancels the booking and restores reserved seats.
- No real payment gateway or actual money transfer is involved.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, JavaScript, Tailwind CSS |
| Build Tool | Vite |
| Routing | React Router |
| HTTP Client | Axios |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT, password hashing |
| Backend Testing | Pytest, HTTPX |
| Frontend Testing | Vitest, React Testing Library |
| Version Control | Git |

## Project Architecture

The application follows a modular monolithic architecture.

```text
evently-platform/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── alembic/
│   │   └── versions/
│   ├── tests/
│   │   └── integration/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── services/
│   │   └── test/
│   ├── package.json
│   └── .env.example
├── .gitignore
├── .python-version
└── README.md
```

## Prerequisites

- Python 3.14
- Node.js and npm
- PostgreSQL
- Git

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Demodox/evently-platform.git
cd evently-platform
```

### 2. Backend Setup

From the project root, create and activate a virtual environment:

**Windows PowerShell**

```powershell
uv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r backend/requirements.txt
```

### 3. PostgreSQL Setup

Start PostgreSQL and create the application database:

```sql
CREATE DATABASE event_booking;
```

### 4. Configure Backend Environment Variables

Navigate to the backend directory:

```powershell
cd backend
Copy-Item .env.example .env
```

Configure `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/event_booking
SECRET_KEY=YOUR_LONG_RANDOM_SECRET
ACCESS_TOKEN_EXPIRE_MINUTES=60
FRONTEND_ORIGIN=http://localhost:5173
```

Replace the example database password and secret with your own values. Use a securely generated secret of at least 32 characters.

Never commit your actual `.env` file.

### 5. Run Database Migrations

From the backend directory:

```powershell
alembic upgrade head
```

This applies the database migrations and creates the required schema.

### 6. Start the Backend

```powershell
uvicorn app.main:app --reload
```

Backend: http://localhost:8000

API documentation: http://localhost:8000/docs

Health check: http://localhost:8000/health

### 7. Create an Admin Account

Register a normal user through the application first.

To promote a trusted account to administrator, execute this SQL in PostgreSQL:

```sql
UPDATE users
SET role = 'admin'
WHERE email = 'your-email@example.com';
```

Log out and log in again to refresh the authenticated user information.

### 8. Frontend Setup

Open another terminal and navigate to the frontend directory:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
```

Configure `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

Start the frontend:

```powershell
npm run dev
```

Frontend: http://localhost:5173

Both backend and frontend servers must be running to use the application locally.

## API Endpoints

All application endpoints use the `/api` prefix.

### Authentication

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/auth/register` | Public |
| POST | `/api/auth/login` | Public |

### Events

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/events` | Public |
| GET | `/api/events/search` | Public |
| POST | `/api/events` | Admin |
| PUT | `/api/events/{event_id}` | Admin |
| DELETE | `/api/events/{event_id}` | Admin |
| POST | `/api/events/{event_id}/add-seats` | Admin |
| POST | `/api/events/{event_id}/book` | Authenticated |

### Bookings

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/bookings/me` | Authenticated |
| POST | `/api/bookings/{booking_id}/cancel` | Booking Owner |

### Categories

| Method | Endpoint | Access |
|---|---|---|
| GET | `/api/categories` | Public |
| POST | `/api/categories` | Admin |
| DELETE | `/api/categories/{category_id}` | Admin |

### Checkout and Payments

| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/events/{event_id}/checkout` | Authenticated |
| POST | `/api/payments/{payment_id}/process` | Authenticated |

Checkout requires an `Idempotency-Key` header. Payment processing accepts a simulated `success` or `failure` outcome.

## Booking and Inventory Rules

1. Ticket quantities must be positive.
2. Users cannot reserve more tickets than available inventory.
3. Past events cannot be booked.
4. Booking records preserve the ticket price at reservation time.
5. Users can only manage their own bookings.
6. A booking cannot be cancelled more than once.
7. Cancellation is not allowed after an event starts.
8. Successful cancellation restores the reserved seats.
9. Event codes must be unique.
10. Events with booking history cannot be deleted.
11. Inventory cannot be reduced below the number of already booked seats.
12. Only administrators can manage events, categories, and inventory.
13. Idempotency protection prevents duplicate booking and checkout requests from creating duplicate reservations.

## Testing

### Backend Tests

Run from the backend directory:

```powershell
python -m pytest -v
```

The backend test suite includes:
- Authentication and authorization.
- Event and category management.
- Booking and cancellation.
- Payment processing.
- Inventory validation.
- PostgreSQL concurrency and idempotency integration tests.

**Latest verified result:**

```text
60 passed, 1 warning
```

### Frontend Tests

Run from the frontend directory:

```powershell
npm run test -- --run
```

**Latest verified result:**

```text
Test Files  3 passed (3)
Tests       10 passed (10)
```

Frontend tests cover navigation, login, and event discovery and checkout interactions.

### Production Build

Run:

```powershell
npm run build
```

**Latest verified result:**

```text
vite v6.4.6 building for production...
1650 modules transformed.
Build successful.
```

The backend