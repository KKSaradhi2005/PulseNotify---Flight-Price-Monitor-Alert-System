# PulseNotify

PulseNotify is a Django REST Framework backend for monitoring flight prices and creating notifications when a flight price reaches a user's configured threshold.

## Features

- JWT-based user authentication
- User registration and login
- Price alert creation and management
- User-specific alerts
- Mock flight price API
- Celery background price monitoring
- Redis as Celery broker/result backend
- Automatic notification generation
- PostgreSQL database
- Custom admin permissions
- Admin summary API
- UserProfile auto-creation using Django signals
- Automated unit tests

## Technology Stack

- Python
- Django
- Django REST Framework
- PostgreSQL
- Redis
- Celery
- Simple JWT
- Docker Compose

## Project Structure

```text
PulseNotify/
│
├── alerts/
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── serializers.py
│   ├── signals.py
│   ├── tasks.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── local.py
│   │   └── production.py
│   ├── celery.py
│   ├── urls.py
│   └── wsgi.py
│
├── docker-compose.yml
├── manage.py
├── requirements.txt
├── .env
└── README.md
```
## Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd PulseNotify
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root.

Example:

```env
SECRET_KEY=your-secret-key
DEBUG=True

DB_NAME=pulsenotify
DB_USER=postgres
DB_PASSWORD=your-postgres-password
DB_HOST=localhost
DB_PORT=5432

REDIS_URL=redis://localhost:6379/0
```

Use your actual database credentials.

**Do not commit `.env` to GitHub.** Add it to `.gitignore`.

## PostgreSQL and Redis

Start the services using Docker Compose:

```bash
docker compose up -d
```

Check the services:

```bash
docker compose ps
```

Stop the services:

```bash
docker compose down
```

## Database Setup

Apply migrations:

```bash
python manage.py migrate
```

Create an admin user:

```bash
python manage.py createsuperuser
```

## Running the Application

PulseNotify uses three processes.

### Terminal 1 — Django Server

```bash
python manage.py runserver
```

The API will be available at:

```text
http://127.0.0.1:8000/
```

### Terminal 2 — Celery Worker

On Windows:

```bash
celery -A config worker --loglevel=info --pool=solo
```

### Terminal 3 — Celery Beat

```bash
celery -A config beat --loglevel=info
```

Celery Beat schedules the periodic price-checking task, while the Celery Worker executes the background tasks.

## API Endpoints

### Authentication

#### Register

```http
POST /api/auth/register/
```

Example request:

```json
{
    "username": "testuser",
    "email": "test@example.com",
    "password": "Test@12345"
}
```

#### Login

```http
POST /api/auth/login/
```

Example request:

```json
{
    "username": "testuser",
    "password": "Test@12345"
}
```

The login endpoint returns JWT access and refresh tokens.

### Price Alerts

#### Create Alert

```http
POST /api/alerts/
```

Requires JWT authentication.

Example:

```json
{
    "origin": "DEL",
    "destination": "BOM",
    "threshold_price": 8000
}
```

#### List Alerts

```http
GET /api/alerts/
```

Returns alerts belonging to the authenticated user.

#### Alert Detail / Deactivation

```http
GET /api/alerts/<alert_id>/
DELETE /api/alerts/<alert_id>/
```

Deleting an alert deactivates it by changing its status to `inactive`.

### Mock Flight Price

```http
GET /api/flights/price/?route=DEL-BOM
```

Returns a mock price for the requested flight route.

### Admin Summary

```http
GET /api/admin/summary/
```

Requires administrator permissions.

The response provides:

- Total alerts
- Active alerts
- Triggered alerts
- Total notifications
- Top routes

## Celery Tasks

The background tasks are defined in:

```text
alerts/tasks.py
```

### `check_prices`

`check_prices` is a Celery `@shared_task` that:

1. Finds active price alerts.
2. Checks the current mock flight price.
3. Compares the price with the alert threshold.
4. Marks matching alerts as `triggered`.
5. Starts the notification process.

### `send_notification`

`send_notification` is a Celery `@shared_task` that creates a `NotificationLog` containing the alert, triggered price, message, and notification timestamp.

## Signals

User profile creation is implemented in:

```text
alerts/signals.py
```

A `UserProfile` is automatically created when a new Django user is created.

The signals are connected through `AppConfig.ready()`.

## Permissions

The custom admin permission is implemented in:

```text
alerts/permissions.py
```

Regular users cannot access the admin summary endpoint, while administrator users can access it.

## Automated Tests

The project contains three unit tests in:

```text
alerts/tests.py
```

Run the tests with:

```bash
python manage.py test
```

Expected result:

```text
Ran 3 tests
OK
```

### Test Result Screenshot

![Screenshot 2026-08-25 081436.png](../../OneDrive/Pictures/Screenshots/Screenshot%202026-08-25%20081436.png)


## Validation Commands

Run the Django system check:

```bash
python manage.py check
```

Check for missing migrations:

```bash
python manage.py makemigrations --check
```

Run all tests:

```bash
python manage.py test
```

## Security

Do not commit secrets or credentials to the repository.

Make sure `.gitignore` contains:

```text
.env
.venv/
__pycache__/
*.pyc
```

JWT tokens and database passwords should not be stored in source code.

## Application Workflow

```text
User
 │
 ├── Register / Login
 │
 ├── Receive JWT
 │
 └── Create Price Alert
          │
          ▼
      PostgreSQL
          │
          ▼
      Celery Beat
          │
          ▼
      check_prices
          │
          ▼
   Compare Flight Price
          │
          ▼
   Threshold Reached
          │
          ├── Alert → triggered
          │
          ▼
   send_notification
          │
          ▼
     NotificationLog
```

## Final Verification

Before submission, verify:

- Django server starts successfully
- PostgreSQL and Redis are running
- Celery Worker starts successfully
- Celery Beat starts successfully
- Authentication works
- Price alerts work
- Admin permissions work
- Celery tasks work
- NotificationLog records are created
- All 3 unit tests pass
- `requirements.txt` is included
- `.env` is not committed
- `settings/base.py`, `settings/local.py`, and `settings/production.py` are included
