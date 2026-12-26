# Student Management REST API

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Flask](https://img.shields.io/badge/Flask-3.1.0-blue)
![Database](https://img.shields.io/badge/Database-SQLite-blue)
[![Python API Tests](https://github.com/pujanrasaili/Students-Management-Api/actions/workflows/python-tests.yml/badge.svg)](https://github.com/pujanrasaili/Students-Management-Api/actions/workflows/python-tests.yml)

**Version: 1.1.0**

A RESTful API developed with Python and Flask for managing student records.
Built as an academic and software engineering portfolio project, it
demonstrates authentication, authorization, database management,
input validation, API security and automated testing.

## Features

- Student CRUD operations
- JWT authentication with password hashing
- Role-based access control
- Administrator account management through CLI commands
- Student search, course filtering and pagination
- Student statistics and GPA aggregation
- Request validation and duplicate record detection
- Database transaction rollback and error handling
- API rate limiting with HTTP 429 responses
- Environment-based configuration
- Interactive Swagger documentation
- 102 automated tests
- GitHub Actions workflow for Windows and Linux

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Programming language |
| Flask | REST API framework |
| Flask-SQLAlchemy | Database ORM |
| Flask-JWT-Extended | Token authentication |
| Flask-Limiter | API rate limiting |
| Werkzeug | Password hashing |
| Flasgger | API documentation |
| SQLite | Database |
| unittest | Automated testing |
| GitHub Actions | Continuous integration |

## Project Structure

```text
student-management-api/
??? app.py
??? config.py
??? models.py
??? auth.py
??? routes.py
??? access_control.py
??? admin_commands.py
??? student_validation.py
??? rate_limiter.py
??? testing_utils.py
??? test_*.py
??? templates/
??? .github/workflows/
??? .env.example
??? .gitignore
??? requirements.txt
??? README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/pujanrasaili/Students-Management-Api.git
cd Students-Management-Api
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux or macOS:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the development server:

```bash
python app.py
```

The application initializes its SQLite database automatically.

- API: http://127.0.0.1:5000
- Swagger UI: http://127.0.0.1:5000/docs
- API specification: http://127.0.0.1:5000/apispec.json

## Configuration

| Environment variable | Purpose | Default |
|---|---|---|
| SECRET_KEY | Flask application secret | Random key |
| JWT_SECRET_KEY | JWT signing secret | Random key |
| DATABASE_URL | Database connection | sqlite:///students.db |
| RATELIMIT_STORAGE_URI | Rate-limit storage | memory:// |

Generate independent persistent secrets in PowerShell:

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:JWT_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

Generate secrets before starting the application.
Keep production secrets outside version control.

Random fallback secrets are suitable for local development but invalidate
existing tokens after application restarts.

The .env.example file documents available settings.
Automatic loading of .env files is not configured.

## Account Administration

Create the initial administrator:

```bash
python -m flask --app app create-admin administrator
```

The command prompts for a password securely.

Public registration creates pending accounts without student access.

Assign read-only access to an existing user:

```bash
python -m flask --app app set-user-role demo_reader reader
```

Revoke student access:

```bash
python -m flask --app app set-user-role demo_reader pending
```

Administrative CLI commands should only be available to trusted operators.

## Role Permissions

| Operation | Pending | Reader | Admin |
|---|---|---|---|
| Login | Yes | Yes | Yes |
| List students | No | Yes | Yes |
| View student | No | Yes | Yes |
| View statistics | No | Yes | Yes |
| Create student | No | No | Yes |
| Update student | No | No | Yes |
| Delete student | No | No | Yes |

Permissions are checked against the current database role on each
protected request.

## Authentication

Register a new account:

```http
POST /api/register
Content-Type: application/json

{
  "username": "demo_reader",
  "password": "ExamplePassword123"
}
```

An administrator must assign an appropriate role before the account
can access student records.

Login:

```http
POST /api/login
Content-Type: application/json

{
  "username": "demo_reader",
  "password": "ExamplePassword123"
}
```

The response contains a JWT access token.

Use the token in protected requests:

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Access tokens expire after one hour.

Tokens are bound to account credentials. Password changes and
account recreation invalidate previous tokens. Legacy tokens
require users to log in again.

## API Endpoints

| Method | Endpoint | Access | Rate limit |
|---|---|---|---|
| POST | /api/register | Public | 3/min |
| POST | /api/login | Public | 5/min |
| GET | /api/students | Reader, Admin | 120/min |
| GET | /api/students/{id} | Reader, Admin | 120/min |
| POST | /api/students | Admin | 30/min |
| PUT | /api/students/{id} | Admin | 30/min |
| DELETE | /api/students/{id} | Admin | 30/min |
| GET | /api/students/stats | Reader, Admin | 60/min |

Rate limits apply per client IP and operation.

## Example Requests

### Create a Student

```http
POST /api/students
Authorization: Bearer YOUR_ADMIN_TOKEN
Content-Type: application/json

{
  "student_id": "STU001",
  "first_name": "Alex",
  "last_name": "Taylor",
  "email": "alex@example.com",
  "course": "Software Engineering",
  "year": 2,
  "gpa": 3.8
}
```

### Search and Filter

```http
GET /api/students?search=Alex&course=Software
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Search and course filters perform case-insensitive literal substring matching. SQL wildcard characters are treated as ordinary text.

### Pagination

```http
GET /api/students?page=1&per_page=20
Authorization: Bearer YOUR_ACCESS_TOKEN
```

| Parameter | Default | Allowed range |
|---|---|---|
| page | 1 | 1-1000000 |
| per_page | 20 | 1-100 |

Paginated responses include:

- students
- total
- page
- per_page
- pages
- has_next
- has_prev

Results are ordered by database ID.

### Student Statistics

```http
GET /api/students/stats
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Example response:

```json
{
  "total_students": 3,
  "average_gpa": 3.5,
  "students_per_course": {
    "Software Engineering": 2,
    "Computer Science": 1
  }
}
```

## Data Models

### User

| Field | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| username | String(80) | Unique username |
| password | String(200) | Password hash |
| role | String(20) | Defaults to pending |

### Student

| Field | Type | Description |
|---|---|---|
| id | Integer | Primary key |
| student_id | String(20) | Unique student identifier |
| first_name | String(50) | Required |
| last_name | String(50) | Required |
| email | String(100) | Unique email address |
| course | String(100) | Required |
| year | Integer | Academic year |
| gpa | Float | Defaults to 0.0 |

## Error Handling

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 400 | Invalid input or duplicate record |
| 401 | Missing or invalid authentication |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 429 | Rate limit exceeded |

Student database IDs outside the supported SQLite integer range return HTTP 404.

Rate-limited responses include a Retry-After header.

## Automated Testing

Run the complete test suite:

```bash
python -B -m unittest discover -v
```

The project contains 102 automated tests covering:

- Application initialization
- Authentication and registration
- Student input validation
- Duplicate record handling
- Database transaction rollback
- Pagination and filtering
- Student CRUD operations
- Statistics
- Role-based authorization
- Administrator CLI commands
- Environment configuration
- Authentication rate limiting
- Student endpoint rate limiting
- JWT account identity and token invalidation

Tests use isolated in-memory SQLite databases and do not require
a production database.

Check dependency compatibility:

```bash
python -m pip check
```

## Continuous Integration

The GitHub Actions workflow is configured to execute the test suite
on Windows and Ubuntu using Python 3.13.

The workflow runs on pushes, pull requests and manual dispatches.

## Security and Deployment Limitations

This project is intended for academic and portfolio purposes.

Before production deployment:

- Configure persistent, independent secret keys.
- Review administrator privileges in existing databases.
- Use HTTPS and a production WSGI server.
- Configure shared rate-limit storage, such as Redis.
- Install the appropriate storage dependencies.
- Configure trusted reverse proxies correctly.
- Implement database backups and migration management.
- Review privacy and data protection requirements.
- Perform additional security and deployment testing.

In-memory rate limits are not shared across application workers.
IP-based limits alone do not prevent distributed attacks.

Do not store real student records in demonstration environments.

## Author

Pujan Rasaili

GitHub: https://github.com/pujanrasaili

## Project Purpose

Developed for academic learning and professional portfolio demonstration.
