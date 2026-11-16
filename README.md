# Nestack Secure Records API

**Cybersecurity Technical Assessment Submission**

## 1. Project Overview

The Nestack Secure Records API is a Python-based REST API developed using FastAPI and SQLite.

The application implements secure user registration, authentication, session management, role-based authorization, and object-level access control.

The primary objective is to protect sensitive records in a multi-user environment where users can access only their own records, while administrators can access records belonging to any user.

### Key Features

- User registration and login
- Secure password hashing using bcrypt
- Cryptographically random session tokens
- Server-side session validation
- One-hour session expiration
- Account-level login lockout
- User and administrator roles
- Object-level record access control
- Input validation and controlled error responses
- Parameterized SQL queries
- Automated security testing using pytest

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.14 |
| API framework | FastAPI |
| Database | SQLite |
| Password hashing | bcrypt |
| Session management | Opaque bearer tokens |
| Request validation | Pydantic |
| Automated testing | pytest |
| API documentation | Swagger UI |

## 3. Project Structure

```text
nestack-secure-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── auth.py
│   ├── database.py
│   ├── dependencies.py
│   ├── records.py
│   ├── schemas.py
│   └── security.py
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   └── test_security.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

The SQLite database is created locally when the application initializes. The virtual environment and local database are excluded from version control.

## 4. API Endpoints

| Method | Endpoint | Description | Expected response |
|---|---|---|---|
| POST | `/register` | Register a new user | 201 |
| POST | `/login` | Authenticate a user | 200 |
| POST | `/records` | Create a record | 201 |
| GET | `/records/{record_id}` | Retrieve an authorized record | 200 |
| GET | `/health` | Check application health | 200 |

### Registration

**Endpoint:** `POST /register`

Example request:

```json
{
  "username": "testuser",
  "password": "StrongPass123"
}
```

A successful registration returns HTTP 201.

Every newly registered account receives the `user` role. Attempts to supply a role during registration are rejected with HTTP 403.

Duplicate usernames return HTTP 409.

### Login

**Endpoint:** `POST /login`

Example request:

```json
{
  "username": "testuser",
  "password": "StrongPass123"
}
```

A successful login returns HTTP 200 and an opaque session token.

Invalid credentials return HTTP 401. Accounts that exceed the failed-login threshold receive HTTP 429.

### Create a Record

**Endpoint:** `POST /records`

Authentication is required.

Example request:

```json
{
  "title": "Security Report",
  "body": "Example confidential record."
}
```

A successful request returns HTTP 201 and the newly created record ID.

### Read a Record

**Endpoint:** `GET /records/{record_id}`

Authentication is required.

- Record owners can retrieve their own records.
- Administrators can retrieve records belonging to any user.
- Unauthorized users receive HTTP 404.

## 5. Installation and Setup

### Prerequisites

- Python 3.14 or a compatible Python version
- Git
- PowerShell or another terminal
- Visual Studio Code (optional)

### Step 1: Clone the repository

```powershell
git clone <YOUR_PRIVATE_REPOSITORY_URL>
cd SohailMev_Nestack_Submission
```

Replace the repository URL with the actual private GitHub repository URL.

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the virtual environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 5: Start the application

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

### Step 6: Open the API documentation

Open the following URL in your browser:

http://127.0.0.1:8001/docs

Swagger UI can be used to test the API endpoints.

### Step 7: Run automated tests

```powershell
python -m pytest -v
```

The automated tests use a separate temporary SQLite database, leaving the development database untouched.

## 6. Security Architecture and Threat Model

### 6.1 Password Storage

**Threat:** An attacker obtains unauthorized access to the users database and attempts to recover user passwords.

**Implementation:**

Passwords are hashed using bcrypt with a work factor of 12.

A unique salt is generated automatically by bcrypt for each password hash.

Plaintext passwords are never stored in the database. Password verification uses bcrypt's password-checking function.

**Why bcrypt?**

Bcrypt is a deliberately slow password-hashing algorithm. Its computational cost makes large-scale offline password guessing more expensive than using a fast general-purpose hash such as SHA-256.

**If the