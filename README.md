
# SocialMediaLite

![CI](https://github.com/houstontristin-oss/SocialMediaLite/actions/workflows/tests.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688)
![Database](https://img.shields.io/badge/Database-SQLite-003B57)
![Coverage Threshold](https://img.shields.io/badge/CI_Coverage_Threshold-95%25-brightgreen)
![Status](https://img.shields.io/badge/Status-Active_Development-orange)

A database-backed social networking application evolving from a university database and data structures assignment into a modern full-stack platform.

SocialMediaLite demonstrates relational database design, REST API development, token-based authentication, automated testing, schema version control, and continuous integration through an incremental software development lifecycle.

## Project Overview

SocialMediaLite provides the backend infrastructure for a lightweight social networking platform, allowing users to register accounts, manage profiles, publish posts, establish social relationships, and retrieve personalized content feeds.

The project prioritizes:

- Separation of concerns and maintainable architecture.
- Data integrity and privacy-conscious design.
- Incremental modernization and backward compatibility.
- Automated regression testing and continuous integration.
- Structured version control and release management.

## Technology Stack

| Layer | Technology |
|---|---|
| Programming language | Python 3.12 |
| REST API | FastAPI |
| Data validation | Pydantic |
| Application server | Uvicorn |
| Database | SQLite |
| Object-relational mapping | SQLAlchemy 2.x |
| Database migrations | Alembic |
| Automated testing | Pytest |
| Coverage analysis | Pytest-cov |
| Static analysis | Ruff |
| Continuous integration | GitHub Actions |
| Version control | Git and GitHub |
| Planned frontend | React and TypeScript |

## Development Roadmap

| Phase | Milestone | Status |
|---|---|---|
| 1 | Database and backend modernization | Complete |
| 2 | REST API development and quality assurance | Complete |
| 3 | React and TypeScript frontend | Planned |
| 4 | Full-stack integration and extended functionality | Planned |
| 5 | Deployment and production hardening | Planned |

---

## Phase 1 — Backend Modernization

The original academic application was refactored into a maintainable backend foundation with improved database integrity, authentication, and separation of responsibilities.

### Implemented Features

- Modernized relational SQLite database schema.
- Salted PBKDF2-SHA256 password hashing.
- Account registration and credential verification.
- Profile retrieval and biography management.
- Post publishing and chronological feeds.
- Follow and unfollow relationships.
- Database uniqueness and referential integrity constraints.
- Separation of persistence, business logic, and CLI interaction.
- Automated integration testing through GitHub Actions.

The original academic database and plaintext credential implementation were retired without transferring legacy credentials into the modernized application.

## Phase 2 — REST API and Backend Engineering

The modernized backend was extended into a REST API using FastAPI, introducing HTTP-based application access, session authentication, database abstraction, schema migrations, and automated quality gates.

### Development Milestones

| Milestone | Implementation |
|---|---|
| API-01 | REST API foundation and health endpoint |
| API-02 | Development tooling and CI configuration |
| API-03 | Account registration and credential validation |
| API-04 | Token-based authentication and session management |
| API-05 | Authenticated user profile management |
| API-06 | Post management and personalized feeds |
| API-07 | Follower management and social relationships |
| API-08 | SQLAlchemy ORM integration |
| API-09 | Alembic database schema version control |
| API-10 | Backend quality assurance and coverage enforcement |

### Authentication and Session Management

- Cryptographically generated opaque session tokens.
- Salted PBKDF2-SHA256 password hashes.
- SHA-256 hashed session token storage.
- Bearer token authorization.
- One-hour session expiration.
- Server-side session revocation.
- Automated authentication and session lifecycle tests.

### User Profile Management

- Authenticated profile retrieval and modification.
- Separation of public and private account information.
- Biography length validation.
- Explicit response schemas to prevent exposure of private account fields.

### Content and Social Relationships

- Authenticated post publishing and retrieval.
- Server-side author identification.
- Post validation with a 280-character limit.
- Follow and unfollow operations.
- Prevention of self-following and duplicate relationships.
- Follower and following list retrieval.
- Personalized chronological feeds based on active relationships.

## REST API Reference

The API uses FastAPI and Pydantic for HTTP request handling, schema validation, and typed responses.

The CLI and REST API share a common service layer and database, avoiding duplicated business logic.

### Available Endpoints

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/health` | Public | Application health check |
| POST | `/auth/register` | Public | Register a user account |
| POST | `/auth/login` | Public | Authenticate and issue a session token |
| GET | `/auth/me` | Protected | Retrieve authenticated user identity |
| POST | `/auth/logout` | Protected | Revoke the active session |
| GET | `/users/me` | Protected | Retrieve personal profile |
| PATCH | `/users/me` | Protected | Update personal biography |
| GET | `/users/{username}` | Protected | Retrieve another user's public profile |
| POST | `/posts` | Protected | Publish a post |
| GET | `/posts/me` | Protected | Retrieve personal posts |
| GET | `/posts/{username}` | Protected | Retrieve another user's posts |
| GET | `/feed` | Protected | Retrieve personalized feed |
| POST | `/users/{username}/follow` | Protected | Follow another user |
| DELETE | `/users/{username}/follow` | Protected | Unfollow another user |
| GET | `/users/me/followers` | Protected | Retrieve followers |
| GET | `/users/me/following` | Protected | Retrieve followed users |

### Interactive API Documentation

When the development server is running:

- [Swagger UI](http://127.0.0.1:8000/docs)
- [ReDoc](http://127.0.0.1:8000/redoc)
- [OpenAPI specification](http://127.0.0.1:8000/openapi.json)

Protected endpoints require a valid bearer token obtained through the login endpoint.

---

## System Architecture

SocialMediaLite uses a layered architecture that separates application interfaces, business logic, authentication, and database persistence.

```mermaid
flowchart TD
    A["React + TypeScript — Planned"] --> B["FastAPI REST API"]
    C["Python CLI"] --> D["Service Layer"]
    B --> D
    B --> E["Authentication & Sessions"]
    D --> F["SQLAlchemy ORM / SQLite Queries"]
    E --> F
    F --> G[("SQLite Database")]
    H["Alembic Migrations"] --> G
    I["Pytest & GitHub Actions"] -.-> B
    I -.-> D
    I -.-> F
```

### Repository Structure

```text
SocialMediaLite/
├── .github/
│   └── workflows/
│       └── tests.yml
├── migrations/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── tests/
│   ├── test_api.py
│   ├── test_migrations.py
│   ├── test_orm.py
│   ├── test_services.py
│   ├── test_sessions.py
│   └── test_validation.py
├── api.py
├── database.py
├── models.py
├── orm.py
├── services.py
├── sessions.py
├── social_media_lite.py
├── alembic.ini
├── pyproject.toml
├── relation_schema.png
├── coverage_report.png
├── ci_pipeline.png
└── README.md
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| `api.py` | HTTP endpoints and response validation |
| `database.py` | SQLite connectivity, schema initialization, password hashing |
| `models.py` | Declarative SQLAlchemy database models |
| `orm.py` | Database engines and transaction-managed ORM sessions |
| `services.py` | Application business logic |
| `sessions.py` | Session creation, verification, and revocation |
| `social_media_lite.py` | Command-line application interface |
| `migrations/` | Version-controlled database schema revisions |
| `tests/` | Automated regression and integration tests |

## Database Architecture

SocialMediaLite uses a relational SQLite database with four application tables and an additional Alembic revision tracking table.

![Database Entity Relationship Diagram](relation_schema.png)

### Relational Entities

| Table | Purpose |
|---|---|
| `users` | Account credentials and profile information |
| `posts` | User-generated content |
| `followers` | Relationships between users |
| `sessions` | Hashed authentication tokens and expiration timestamps |
| `alembic_version` | Database schema revision tracking |

Primary keys, foreign keys, unique constraints, check constraints, and cascading deletion rules maintain relational integrity.

### SQLAlchemy Persistence

- Declarative ORM models.
- Transaction-managed database sessions.
- Foreign key enforcement.
- Incremental modernization of existing database operations.
- Backward compatibility with existing SQLite records.

The persistence layer currently combines SQLAlchemy ORM operations with existing parameterized SQLite queries. This incremental approach preserves application behavior while preparing for future PostgreSQL integration.

### Database Schema Version Control

Alembic manages versioned database schema migrations.

- Metadata-driven migration generation.
- Version-controlled schema revisions.
- Explicit database targeting.
- Reversible baseline migrations.
- Automated migration compatibility tests.
- Existing database baseline registration.

The initial database schema revision is `dad58e91c1c6`.

### Legacy Database Compatibility

Existing SQLite records were backed up and preserved during the introduction of Alembic.

SQLAlchemy reflection may report differences in legacy inline foreign key definitions and SQLite integer primary key nullability. Native SQLite diagnostics and automated compatibility tests verify the relevant constraints.

Fresh Alembic-managed databases pass schema consistency checks. Legacy schema normalization remains a documented maintenance task.

---

## Software Quality and Testing

The project follows a structured software development workflow with automated regression testing, static analysis, feature branches, and pull request validation.

### Backend Quality Metrics

The following results were recorded at the API-10 development milestone.

| Quality Metric | Result |
|---|---|
| Automated tests | 61 passing |
| Core backend statement coverage | 100% |
| Covered statements | 327/327 |
| Minimum CI coverage threshold | 95% |
| REST API endpoints | 16 |
| Dependency compatibility | No broken requirements |
| Static analysis | Ruff |

Coverage measures execution of statements across the six designated backend modules. It does not guarantee the absence of software defects.

### Statement Coverage

| Module | Coverage |
|---|---:|
| `api.py` | 100% |
| `database.py` | 100% |
| `models.py` | 100% |
| `orm.py` | 100% |
| `services.py` | 100% |
| `sessions.py` | 100% |
| **Total** | **100%** |

![Backend Code Coverage](coverage_report.png)

### Testing Strategy

- API integration and HTTP response validation.
- Authentication and authorization testing.
- Account validation and password verification.
- Service-layer boundary testing.
- Database integrity and persistence testing.
- ORM compatibility testing.
- Migration upgrade and downgrade testing.
- Legacy database regression testing.
- Simulated service failures through monkeypatching.

Automated tests use isolated temporary databases to prevent interference with persistent application data.

## Continuous Integration

GitHub Actions automatically validates changes on pushes and pull requests.

```mermaid
flowchart LR
    A["Push / Pull Request"] --> B["Install Dependencies"]
    B --> C["Dependency Validation"]
    C --> D["Ruff Linting"]
    D --> E["Automated Tests"]
    E --> F["95% Coverage Gate"]
    F --> G["Upload Coverage Artifact"]
```

### CI Workflow Evidence

![GitHub Actions Coverage Artifact](ci_pipeline.png)

Successful workflows publish an independently generated HTML coverage report as the `backend-coverage` artifact.

[View GitHub Actions workflow history](https://github.com/houstontristin-oss/SocialMediaLite/actions)

### Development Workflow

1. Synchronize with the main branch.
2. Create a dedicated feature branch.
3. Implement and document changes.
4. Execute local linting and automated tests.
5. Validate staged changes using Git.
6. Submit a pull request.
7. Verify continuous integration results.
8. Merge validated changes.
9. Synchronize the local repository.

This workflow provides traceable development history, reproducible validation, and incremental feature delivery.

---

## Getting Started

### Prerequisites

- Python 3.12 or newer
- Git
- pip

### Installation

```bash
git clone https://github.com/houstontristin-oss/SocialMediaLite.git
cd SocialMediaLite

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### Start the REST API

```bash
python -m uvicorn api:app --reload
```

The API is available at:

```text
http://127.0.0.1:8000
```

Verify application availability:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

Open Swagger UI at:

http://127.0.0.1:8000/docs

### Run the CLI Application

```bash
python social_media_lite.py
```

The CLI and REST API share the same local SQLite database.

## Running Tests

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Validate dependencies:

```bash
python -m pip check
```

Run static analysis:

```bash
python -m ruff check .
```

Execute automated tests:

```bash
python -m pytest
```

Generate a coverage report:

```bash
python -m pytest \
  --cov=api \
  --cov=database \
  --cov=models \
  --cov=orm \
  --cov=services \
  --cov=sessions \
  --cov-report=term-missing \
  --cov-report=html \
  --cov-fail-under=95
```

Open `htmlcov/index.html` in a browser to inspect the generated coverage report.

## Database Migration Commands

Migrations require an explicitly configured database path.

To experiment safely, create a temporary migration database:

```bash
export SOCIAL_MEDIA_MIGRATION_DB="$(mktemp -d)/migration_test.db"

python -m alembic upgrade head
python -m alembic current
python -m alembic check
```

### Migration Reference

| Command | Purpose |
|---|---|
| `alembic current` | Display the active schema revision |
| `alembic history` | Display migration history |
| `alembic upgrade head` | Apply pending migrations |
| `alembic check` | Detect ORM schema differences |
| `alembic downgrade base` | Reverse migrations on a disposable database |

Always back up persistent databases before applying schema changes.

Do not apply the initial creation migration to an existing unversioned database without first validating its schema. Never execute destructive downgrades against persistent application data.

---

## Phase 3 — Frontend Development

Planned implementation:

- React and TypeScript application.
- Responsive user interface.
- Registration and login views.
- Authenticated navigation.
- User profile pages.
- Post composition.
- Personalized feed interface.
- Follower and following management.
- REST API integration.
- Frontend testing.

## Phase 4 — Full-Stack Integration

Planned implementation:

- Likes and comments.
- User discovery and search.
- Content pagination.
- Improved error handling.
- End-to-end testing.
- Responsive and accessible interface improvements.

## Phase 5 — Deployment and Production Hardening

Planned implementation:

- PostgreSQL database integration.
- Docker containerization.
- Environment-specific configuration.
- Application deployment.
- Logging and monitoring.
- Authentication rate limiting.
- Security and dependency review.
- Production database migration procedures.

## Known Limitations

SocialMediaLite is an educational and portfolio engineering project and is not currently intended for production use.

- The ORM migration is incremental rather than complete.
- Legacy SQLite schema reflection discrepancies remain documented.
- Starlette TestClient currently produces a dependency deprecation warning.
- Dependency compatibility checks are not a substitute for security vulnerability scanning.
- Production security hardening, rate limiting, and deployment infrastructure remain planned.

## Author

**Tristin Houston**

Computer Science & Information Systems — University of Vermont

- [GitHub](https://github.com/houstontristin-oss)
- [Professional Portfolio](https://houstontristin-oss.github.io/CareerWebsite/)
