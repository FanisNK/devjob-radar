# DevJob Radar

A REST API for managing, searching, and tracking developer job opportunities, built with Python, FastAPI, and PostgreSQL.

## Project Overview

DevJob Radar is a backend application designed to help users manage developer job listings and track their job applications.

The project demonstrates practical backend development skills, including REST API design, authentication and authorization, database integration, data validation, filtering, pagination, error handling, database migrations, and automated testing.

## Tech Stack

- **Python** — programming language
- **FastAPI** — REST API framework
- **PostgreSQL** — relational database
- **SQLAlchemy 2.0** — ORM
- **Alembic** — database migrations
- **Pydantic** — data validation and settings management
- **PyJWT** — JWT authentication
- **Argon2** — password hashing
- **Pytest** — automated testing

## Features

### Authentication and Authorization
- User registration and login.
- Password hashing using Argon2.
- JWT-based authentication.
- Protected API endpoints.
- User-specific access control for job listings and applications.

### Job Management
- Create, retrieve, update, and delete job listings (CRUD).
- Validate job data using Pydantic.
- Prevent duplicate job URLs.
- Validate salary ranges.
- Handle missing resources and database conflicts with appropriate HTTP status codes.

### Job Search and Filtering
- Search jobs by title and company.
- Filter jobs by location.
- Filter by salary range.
- Filter by work mode (remote, hybrid, onsite).
- Filter by employment type.
- Filter by publication date range.
- Sort jobs by publication date and salary.
- Paginate job listing results.

### Application Tracking
- Track applications to job listings.
- Manage application statuses: applied, interview, rejected, accepted.
- Store notes for each application.
- Prevent duplicate applications.
- Enforce user-specific access control.

### Database and Testing
- PostgreSQL database integration using SQLAlchemy.
- Database schema management with Alembic migrations.
- Automated API tests using Pytest and FastAPI TestClient.
- Separate test database configuration.

## Project Structure

```text
devjob-radar/
├── app/
│   ├── api/
│   │   └── endpoints/
│   │       ├── jobs.py
│   │       ├── applications.py
│   │       └── auth.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── security.py
│   ├── models/
│   │   ├── job.py
│   │   ├── user.py
│   │   └── application.py
│   ├── schemas/
│   │   ├── job.py
│   │   ├── user.py
│   │   └── application.py
│   ├── services/
│   │   ├── job_service.py
│   │   ├── user_service.py
│   │   └── application_service.py
│   └── main.py
├── migrations/
│   └── versions/
├── tests/
│   ├── conftest.py
│   ├── test_health.py
│   ├── test_jobs.py
│   ├── test_auth.py
│   └── test_applications.py
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.14.2
- PostgreSQL
- Git

### 1. Clone the repository

```bash
git clone https://github.com/FanisNK/dev-job-radar.git
cd dev-job-radar
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Update the environment variables in `.env`, including your PostgreSQL connection string and JWT configuration.

### 5. Apply database migrations

```bash
alembic upgrade head
```

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## Running Tests

Configure a separate test database using `.env.test`, then run:

```bash
pytest
```

The test suite covers authentication, job management, filtering, sorting, pagination, application tracking, data validation, and error handling.

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register a new user |
| POST | `/api/v1/auth/login` | Authenticate and obtain an access token |

### Jobs

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/jobs/` | Create a job listing |
| GET | `/api/v1/jobs/` | Retrieve and filter job listings |
| GET | `/api/v1/jobs/{job_id}` | Retrieve a job by ID |
| PUT | `/api/v1/jobs/{job_id}` | Update a job listing |
| DELETE | `/api/v1/jobs/{job_id}` | Delete a job listing |

### Applications

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/applications/` | Create a job application |
| GET | `/api/v1/applications/` | Retrieve user applications |
| GET | `/api/v1/applications/{application_id}` | Retrieve an application by ID |
| PUT | `/api/v1/applications/{application_id}` | Update an application |
| DELETE | `/api/v1/applications/{application_id}` | Delete an application |

## Project Status

The project is under active development. Future improvements may include caching, additional search capabilities, and deployment.
