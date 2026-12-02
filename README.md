<div align="center">

# SewaBook API #

**A Role-Based Service Marketplace, Booking & Payment REST API**

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.x-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/Django_REST_Framework-API-ff1709?style=for-the-badge&logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Relational_DB-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![JWT](https://img.shields.io/badge/Auth-SimpleJWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)](https://django-rest-framework-simplejwt.readthedocs.io/)

[![Status](https://img.shields.io/badge/Status-Active_Development-2ea44f?style=flat-square)]()
[![Architecture](https://img.shields.io/badge/Architecture-RESTful_%7C_Modular_Apps-blue?style=flat-square)]()

[Architecture & ERD](#-database-architecture) •
[Engineering Highlights](#-engineering-highlights) •
[API Reference](#-api-reference-implemented) •
[Local Setup](#-local-development-setup) •
[Roadmap](#-engineering-roadmap)

</div>

---

## Overview

**SewaBook API** is the backend engine for a local service-booking marketplace built with **Django**, **Django REST Framework**, and **PostgreSQL**. It models two distinct user workflows—**Customers** (who discover, schedule, and pay for services) and **Service Providers** (who publish services and fulfill bookings)—backed by stateless JWT authentication and a normalized relational schema.

> **Current Build Status:** Core architecture, custom role-based authentication, and the relational database schema (`User`, `Service`, `Booking`, `Payment`) are implemented and migrated. Service/Booking CRUD endpoints, Khalti payment verification, Swagger docs, and automated tests are actively being built in upcoming milestones (see [Roadmap](#-engineering-roadmap)).

---

## Engineering Highlights

Key architectural and security decisions implemented in the codebase:

- **Fail-Closed Global Permissions:** DRF defaults to `IsAuthenticated` globally (`config/settings.py`), ensuring endpoints are protected unless explicitly opened (e.g., `/register/`, `/login/`).
- **Privilege Escalation Prevention:** `UserProfileSerializer` enforces `role`, `id`, `username`, and `date_joined` as `read_only_fields`, preventing users from altering their `CUSTOMER` / `PROVIDER` role via profile updates.
- **Stateless JWT Auth:** Configured with `SimpleJWT` (`Bearer` header, 60-minute access tokens, 7-day refresh tokens) for decoupled frontend/mobile consumption.
- **Input & Constraint Integrity:** Custom 10-digit numeric validation on `phone_number`, Django password policy validators (`validate_password`), and database-level `unique` constraints on `email`, `phone_number`, and payment `pidx`.
- **Idempotent Payment Design:** `Payment` enforces a `OneToOneField` relationship with `Booking` and a unique `pidx` reference to prevent duplicate payment records per booking.
- **Environment-Driven Configuration:** All sensitive credentials (`SECRET_KEY`, database credentials, `DEBUG`) are decoupled from source control via `python-decouple`.

---

## Database Architecture

The data layer is normalized across two modular Django apps (`users` and `bookings`) in PostgreSQL:

```mermaid
erDiagram
    USER ||--o{ SERVICE : "offers (provider)"
    USER ||--o{ BOOKING : "places (customer)"
    SERVICE ||--o{ BOOKING : "scheduled_for"
    BOOKING ||--|| PAYMENT : "settled_by"

    USER {
        bigint id PK
        varchar username UK
        varchar email UK
        varchar phone_number UK "10 digits, nullable"
        varchar role "CUSTOMER | PROVIDER"
        datetime date_joined
    }

    SERVICE {
        bigint id PK
        bigint provider_id FK
        varchar title
        text description
        varchar category
        decimal price "max_digits=10, dp=2"
        bigint duration_minutes "default=60"
        boolean is_active "default=True"
        datetime created_at
        datetime updated_at
    }

    BOOKING {
        bigint id PK
        bigint customer_id FK
        bigint service_id FK
        date booking_date
        time booking_time
        text notes
        varchar status "PENDING | CONFIRMED | COMPLETED | CANCELED"
        datetime created_at
        datetime updated_at
    }

    PAYMENT {
        bigint id PK
        bigint booking_id FK "OneToOne"
        decimal amount "max_digits=10, dp=2"
        varchar pidx UK "Gateway transaction ID"
        varchar status "INITIATED | COMPLETED | FAILED"
        datetime created_at
        datetime updated_at
    }
```

---

## Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.12+ | Core application runtime |
| **Framework** | Django & Django REST Framework | Modular apps, ORM, serialization, REST API |
| **Database** | PostgreSQL | Relational storage & transactional integrity |
| **Authentication** | `djangorestframework-simplejwt` | Stateless JWT access & refresh token lifecycle |
| **Configuration** | `python-decouple` | `.env`-based secret and environment management |

---

## Project Structure

```text
sewabook-api/
├── config/                 # Project configuration, root URL routing, WSGI/ASGI
│   ├── settings.py
│   └── urls.py
├── users/                  # Custom User model, JWT auth & profile management
│   ├── migrations/
│   ├── admin.py
│   ├── models.py           # AbstractUser extension with Role & phone_number
│   ├── serializers.py      # RegisterSerializer & UserProfileSerializer
│   ├── urls.py             # /api/auth/* routes
│   └── views.py            # RegisterView & UserProfileView
├── bookings/               # Core domain models (Service, Booking, Payment)
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── tests.py
│   └── views.py
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

---

## API Reference (Implemented)

Base URL: `/api/auth/`

| Method | Endpoint | Permission | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | `AllowAny` | Register a `CUSTOMER` or `PROVIDER` account |
| `POST` | `/api/auth/login/` | `AllowAny` | Authenticate & receive JWT `access` / `refresh` tokens |
| `POST` | `/api/auth/refresh/` | `AllowAny` | Obtain a new `access` token using a valid `refresh` token |
| `GET` | `/api/auth/me/` | `IsAuthenticated` | Retrieve authenticated user's profile |
| `PUT` / `PATCH` | `/api/auth/me/` | `IsAuthenticated` | Update profile fields (`role` and `username` remain immutable) |

<details>
<summary><strong>Sample Request & Response: User Registration & Login</strong></summary>

#### `POST /api/auth/register/`
**Request:**
```json
{
  "username": "aarav_provider",
  "email": "aarav@example.com",
  "first_name": "Aarav",
  "last_name": "Shrestha",
  "phone_number": "9841000000",
  "role": "PROVIDER",
  "password": "StrongPassword@123",
  "password2": "StrongPassword@123"
}
```

**Response (`201 Created`):**
```json
{
  "id": 1,
  "username": "aarav_provider",
  "email": "aarav@example.com",
  "first_name": "Aarav",
  "last_name": "Shrestha",
  "phone_number": "9841000000",
  "role": "PROVIDER"
}
```

#### `POST /api/auth/login/`
**Request:**
```json
{
  "username": "aarav_provider",
  "password": "StrongPassword@123"
}
```

**Response (`200 OK`):**
```json
{
  "refresh": "<jwt_refresh_token>",
  "access": "<jwt_access_token>"
}
```

**Authenticated Requests Header:**
```http
Authorization: Bearer <jwt_access_token>
```

</details>

---

## Local Development Setup

### Prerequisites
- Python `3.10+`
- PostgreSQL `14+`
- `git`

### 1. Clone the repository
```bash
git clone https://github.com/binitthapa/sewabook-api.git
cd sewabook-api
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file in the project root (refer to `.env.example`):

| Variable | Description | Example |
| :--- | :--- | :--- |
| `SECRET_KEY` | Django cryptographic signing key | `django-insecure-change-me` |
| `DEBUG` | Enable/disable debug mode (`True`/`False`) | `True` |
| `DB_NAME` | PostgreSQL database name | `sewabook_db` |
| `DB_USER` | PostgreSQL username | `postgres` |
| `DB_PASSWORD` | PostgreSQL password | `your_password` |
| `DB_HOST` | Database host | `localhost` |
| `DB_PORT` | Database port | `5432` |

### 5. Apply database migrations & run server
Ensure your PostgreSQL database (`DB_NAME`) exists, then run:
```bash
python manage.py migrate
python manage.py createsuperuser  # Optional: access /admin/
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

---

## Engineering Roadmap

- [x] **Phase 1 — Foundation & Auth:** Project scaffolding, PostgreSQL setup, custom `User` model (`CUSTOMER` / `PROVIDER`), JWT auth (`/register/`, `/login/`, `/refresh/`, `/me/`), and normalized `Service` / `Booking` / `Payment` schema.
- [ ] **Phase 2 — Service & Booking APIs:** Role-based object permissions, `Service` & `Booking` CRUD, search/filtering (`django-filter`), booking status state transitions, and query optimization (`select_related` / `prefetch_related`).
- [ ] **Phase 3 — Payments & Testing:** Khalti Sandbox payment initiation & server-side verification wrapped in `transaction.atomic()`, plus unit/integration test suite (`APITestCase`).
- [ ] **Phase 4 — Documentation & Deployment:** Interactive OpenAPI/Swagger documentation (`drf-spectacular`), Gunicorn + WhiteNoise configuration, and live deployment on Render.

---

## Author

**Binit Thapa**  
*BSc.CSIT Undergraduate | Backend Developer (Python / Django) | Former IT & QA Intern @ Nepal Rastra Bank*

- **GitHub:** [@binitthapa](https://github.com/binitthapa)
- **LinkedIn:** [linkedin.com/in/binit-thapa](https://www.linkedin.com/in/binit-thapa/)
- **Email:** binitthapa01@gmail.com