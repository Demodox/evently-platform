# Evently — Event Ticket Booking System

A full-stack event discovery and ticket booking application built with **FastAPI, PostgreSQL, SQLAlchemy, React, and Tailwind CSS**.

Evently allows users to discover upcoming events, search using different filters, book tickets, and manage their bookings. Administrators can manage events, ticket inventory, and event categories through an admin dashboard.

---

## Features

### User Features
- User registration and login with JWT authentication.
- Role-based access control.
- Browse upcoming events.
- Search and filter events by name, venue, category, date, and ticket price.
- Book multiple tickets based on seat availability.
- View personal booking history.
- Cancel bookings before the event starts.
- Automatic seat restoration after successful cancellation.

### Admin Features
- Create, update, and delete events.
- Manage event categories.
- Add additional seats to existing events.
- Manage event inventory.
- Protected admin dashboard.

### Backend Features
- RESTful API built with FastAPI.
- PostgreSQL database integration.
- SQLAlchemy ORM.
- Alembic database migrations.
- JWT-based authentication.
- Password hashing.
- Input validation using Pydantic.
- Transaction-safe booking operations.
- Booking price snapshots.
- Validation against duplicate event codes and invalid bookings.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 18, JavaScript, Tailwind CSS |
| Build Tool | Vite |
| Routing | React Router |
| HTTP Client | Axios |
| Icons | Lucide React |
| Backend | Python 3.14, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT, password hashing |
| Backend Testing | Pytest, HTTPX |
| Frontend Testing | Vitest, React Testing Library |
| Version Control | Git |

---

## Project Architecture

The project follows a modular monolithic architecture.

```text
event-ticket-booking-system/
|
|-- backend/
|   |-- app/
|   |   |-- core/
|   |   |-- models/
|   |   |-- routers/
|   |   |-- schemas/
|   |   |-- services/
|   |   |-- config.py
|   |   |-- database.py
|   |   |-- main.py
|   |   |-- __init__.py
|   |
|   |-- alembic/
|   |-- tests/
|   |-- requirements.txt
|   |-- .env.example
|
|-- frontend/
|   |-- src/
|   |   |-- components/
|   |   |-- context/
|   |   |-- pages/
|   |   |-- services/
|   |   |-- test/
|   |   |-- App.jsx
|   |
|   |-- package.json
|   |-- .env.example
|
|-- prompts/
|   |-- README.md
|
|-- screenshots/
|   |-- home.png
|   |-- login.png
|   |-- admin-dashboard.png
|   |-- my-bookings.png
|
|-- .gitignore
|-- .python-version
|-- README.md
```

The frontend communicates with the backend through REST APIs. The backend handles authentication, authorization, business rules, database operations, and booking management.

---

## Prerequisites

Install the following before running the application:

- Python 3.14
- Node.js and npm
- PostgreSQL
- Git

---

## Local Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/event-ticket-booking-system.git
cd event-ticket-booking-system
```

### 2. Backend Setup

Create and activate a Python virtual environment from the project root.

**Windows PowerShell:**

```powershell
uv venv
.\venv\Scripts\Activate.ps1
```

Alternatively, use Python's built-in virtual environment:

```powershell
py -3.14 -m venv venv
.\venv\Scripts\Activate.ps1
```

Install backend dependencies:

```powershell
pip install -r backend/requirements.txt
```

### 3. PostgreSQL Database Setup

Start PostgreSQL and create a database named:

```sql
CREATE DATABASE event_booking;
```

### 4. Configure Environment Variables

Navigate to the backend directory:

```powershell
cd backend
Copy-Item .env.example .env
```

Update `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/event_booking
SECRET_KEY=YOUR_LONG_RANDOM_SECRET
ACCESS_TOKEN_EXPIRE_MINUTES=60
FRONTEND_ORIGIN=http://localhost:5173
```

Replace the database username, password, and secret key with your own values.

Never commit your actual `.env` file.

### 5. Run Database Migrations

From the backend directory:

```powershell
alembic upgrade head
```

This applies the existing database migrations and creates the required tables.

### 6. Start the Backend Server

```powershell
uvicorn app.main:app --reload
```

Backend URL:

http://localhost:8000

Interactive API documentation:

http://localhost:8000/docs

Health check:

http://localhost:8000/health

### 7. Create an Admin Account

Register an account through the application first.

Public registration creates a normal user account. To promote a trusted account to admin, execute the following SQL in PostgreSQL:

```sql
UPDATE users
SET role = 'admin'
WHERE email = 'your-email@example.com';
```

Log out and log in again to refresh the authenticated user information.

---

## Frontend Setup

Open another terminal and navigate to the frontend directory:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Create the frontend environment file:

```powershell
Copy-Item .env.example .env
```

Configure `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

Start the development server:

```powershell
npm run dev
```

Frontend URL:

http://localhost:5173

The backend and frontend servers must both be running while using the application locally.

---

## API Endpoints

All application APIs use the `/api` prefix.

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

---

## Booking Business Rules

The application enforces the following rules:

1. Users cannot book more tickets than the available inventory.
2. Users cannot book tickets for past events.
3. Ticket quantities must be positive.
4. The booking stores the ticket price at the time of purchase.
5. Users can only cancel their own bookings.
6. A booking cannot be cancelled more than once.
7. Cancellation is not allowed after an event starts.
8. Seats are restored when a booking is successfully cancelled.
9. Event codes must be unique.
10. Events with booking history cannot be deleted.
11. Event inventory cannot be reduced below the number of already booked seats.
12. Only administrators can manage events, categories, and seat inventory.

---

## Screenshots

The following screenshots demonstrate the application interface.

### Home — Event Discovery

![Home Page](screenshots/home.png)

### Login

![Login Page](screenshots/login.png)

### Admin Dashboard

![Admin Dashboard](screenshots/admin-dashboard.png)

### My Bookings

![My Bookings](screenshots/my-bookings.png)

---

## Testing and Test Report

The project includes backend API and business-logic tests, along with frontend component tests.

### Backend Tests

Testing framework: **Pytest**

Run from the backend directory:

```powershell
python -m pytest -v
```

Latest test results:

```text
46 passed, 1 warning
```

Test coverage by module:

| Test Module | Tests Passed |
|---|---:|
| Authentication | 4 |
| Bookings | 11 |
| Categories | 7 |
| Events | 24 |
| **Total** | **46** |

### Frontend Tests

Testing frameworks: **Vitest and React Testing Library**

Run from the frontend directory:

```powershell
npm test -- --run
```

Latest test results:

```text
Test Files  2 passed (2)
Tests       6 passed (6)
```

Frontend tests cover login form rendering, successful login, failed login, and role-based navigation and profile dropdown behavior.

### Production Build

Run:

```powershell
npm run build
```

Latest result:

```text
vite v6.4.6 building for production...
✓ 1650 modules transformed.
✓ built successfully
```

### Test Summary

| Verification | Result |
|---|---|
| Backend automated tests | 46 passed |
| Frontend automated tests | 6 passed |
| Frontend production build | Successful |

The backend test run reported one non-blocking Starlette deprecation warning related to HTTPX integration.

These results represent the latest local verification performed during development.

---

## Test-Driven Development Approach

The project was developed using a test-driven development workflow:

1. Identify a requirement or business rule.
2. Write a test for the expected behavior.
3. Run the test to verify the current behavior.
4. Implement the required functionality.
5. Run the test again.
6. Refactor and verify that existing tests still pass.

Backend tests cover authentication, event management, category management, booking validation, cancellation, permissions, and inventory updates.

Frontend tests cover important authentication and navigation interactions.

---

## My AI Usage

AI tools were used as development assistants throughout this assessment.

**Tool used:** ChatGPT

### How AI Assisted

- Discussing project requirements and application architecture.
- Planning the backend API structure and database models.
- Understanding FastAPI, SQLAlchemy, PostgreSQL, and Alembic.
- Reviewing authentication and authorization implementation.
- Understanding booking validation and inventory management.
- Debugging implementation and configuration issues.
- Developing and improving automated tests.
- Implementing and refining React components.
- Understanding frontend testing with Vitest and React Testing Library.
- Preparing project documentation and setup instructions.

### My Contribution and Verification

I used AI as an assistant rather than treating generated code as automatically correct.

I worked through the implementation step by step, ran the application locally, tested API behavior, reviewed errors, made changes, and verified the final results using automated tests and the production build.

The final implementation and behavior were checked in the local development environment.

### Original AI Conversation History

The `prompts/` directory contains the original AI conversation history or public share links used during this assessment.

These conversations document the development process and AI assistance.

---

## Future Improvements

Potential improvements include:

- Email confirmation and booking notifications.
- Payment gateway integration.
- Event pagination and advanced sorting.
- Deployment with a production database.
- More frontend component and integration tests.
- Automated CI/CD pipeline.

---

## License

This project was developed as part of a technical assessment.

