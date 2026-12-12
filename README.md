# SocialMediaLite

A database-backed social networking application evolving from a university Python/SQLite assignment into a full-stack platform.


## Phase 1 — Backend foundation

- Register and sign in using salted PBKDF2-SHA256 password hashes.
- View and edit profiles without exposing password hashes.
- Publish posts and browse a personalized feed.
- Follow and unfollow users using relational joins.
- Enforce uniqueness, referential integrity, and post length in SQLite.
- Separate persistence, business logic, and the CLI for future API integration.
- Run automated integration tests in GitHub Actions.


## REST API

SocialMediaLite exposes a REST API built with FastAPI.

### Start the development server

    python -m uvicorn api:app --reload


### API Endpoints

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| GET | `/health` | Public | Application health check |
| POST | `/auth/register` | Public | Register a user account |
| POST | `/auth/login` | Public | Authenticate and issue a session token |
| GET | `/auth/me` | Protected | Retrieve authenticated user identity |
| POST | `/auth/logout` | Protected | Revoke the active session |
| GET | `/users/me` | Protected | Retrieve personal account profile |
| PATCH | `/users/me` | Protected | Update personal biography |
| GET | `/users/{username}` | Protected | Retrieve another user's public profile |
| POST | `/posts` | Protected | Publish a new post |
| GET | `/posts/me` | Protected | Retrieve personal posts |
| GET | `/posts/{username}` | Protected | Retrieve another user's posts |
| GET | `/feed` | Protected | Retrieve personalized social feed |
| POST | `/users/{username}/follow` | Follow a user |
| DELETE | `/users/{username}/follow` | Unfollow a user |
| GET | `/users/me/followers` | Retrieve followers |
| GET | `/users/me/following` | Retrieve followed users |


### API Architecture

The REST API uses FastAPI and Pydantic for HTTP request
handling, schema validation, and typed responses.

The API and CLI share a common service layer and SQLite
database, avoiding duplicated business logic.

Automated API tests use isolated temporary databases to
prevent interference with persistent application data.

Token-based authentication and protected endpoints are
planned for the next development milestone.


### Interactive API Documentation

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI specification: http://127.0.0.1:8000/openapi.json


### Authentication and Session Management

- Salted PBKDF2-SHA256 password hashing.
- Cryptographically generated opaque session tokens.
- SHA-256 hashed token storage.
- One-hour session expiration.
- Bearer token authorization.
- Server-side session revocation.
- Automated authentication and session lifecycle tests.

### Profile Management

- Authenticated profile retrieval and modification.
- Separation of public and private profile information.
- Biography length validation.
- Explicit response schemas to prevent exposure of private account fields.
- Automated tests for profile persistence, validation, and authorization.

### Content Management and Personalized Feeds

- Authenticated post publishing and retrieval.
- Server-side author identification through session tokens.
- Post content validation with a 280-character limit.
- Chronological feed retrieval using relational SQL queries.
- Shared persistence between the CLI and REST API.
- Automated integration tests for content validation,
  retrieval, and authorization.

### Social Relations and Personalized Feeds

- Authenticated follow and unfollow operations.
- Prevention of self-following and duplicate relationships.
- Retrieval of follower and following lists.
- Personalized feeds based on active user relationships.
- Automated integration tests covering relationship
  management and feed consistency.

## Database Architecture

SocialMediaLite uses a relational SQLite database with
SQLAlchemy 2.0 ORM models representing users, posts,
follower relationships, and authentication sessions.

![Database Entity Relationship Diagram](relation_schema.png)

The ORM is being integrated incrementally to preserve
existing application behavior, database integrity,
and backward compatibility.

### Persistence Layer

- Declarative ORM models for users, posts, follower
  relationships, and authentication sessions.
- Primary keys, foreign keys, and relational constraints.
- Transaction-managed SQLAlchemy sessions.
- Incremental migration from raw SQL to ORM operations.
- Backward compatibility with existing SQLite records.
- Isolated database integration testing.

The persistence layer currently combines SQLAlchemy ORM
operations with existing SQL-based services. This
incremental approach preserves application functionality
while preparing for managed database migrations and
future PostgreSQL integration.

#### Legacy Database Compatibility

Existing SQLite databases can be registered with the
initial Alembic revision after backup and schema validation.

SQLAlchemy schema reflection may report differences in
legacy inline foreign key definitions and SQLite integer
primary key nullability.

Native SQLite integrity checks and automated compatibility
tests verify the corresponding database constraints.

Fresh Alembic-managed databases pass ORM schema consistency
checks. Legacy schema normalization remains a future
maintenance task.



## Software Quality and Testing

![CI](https://github.com/houstontristin-oss/SocialMediaLite/actions/workflows/tests.yml/badge.svg?branch=main)

The project follows a structured development workflow
with automated regression testing, static analysis,
feature branches, and pull request validation.

| Quality Metric | Result |
|---|---|
| Core backend statement coverage | 100% |
| Statements covered | 327/327 |
| Minimum CI coverage threshold | 95% |
| Python version | 3.12 |
| REST API endpoints | 16 |
| Static analysis | Ruff |
| Testing framework | Pytest |
| Continuous integration | GitHub Actions |

### Code Coverage Report

![Backend Code Coverage](coverage_report.png)

### Testing Strategy

- Authentication and authorization testing.
- REST API integration testing.
- Password verification and validation testing.
- Database integrity and persistence testing.
- SQLAlchemy ORM compatibility testing.
- Alembic migration and rollback testing.
- Legacy database compatibility testing.
- Service-layer boundary and regression testing.

### Continuous Integration

Every push and pull request triggers automated
dependency validation, Ruff linting, regression
testing, and coverage analysis.

The CI pipeline enforces a minimum of 95% statement
coverage across the core backend modules and publishes
an HTML coverage report as a workflow artifact.



## Run locally

Requires Python 3.10+; the current phase uses only the standard library.

```bash
python3 social_media_lite.py
```

Register an account when prompted. The application creates a fresh local database on first launch. The original academic database used plaintext passwords and is retired; no legacy credentials are migrated. Never reuse those passwords elsewhere. The old files remain in Git history.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Architecture

```text
social_media_lite.py   CLI
services.py            Business logic
database.py            Schema, connections, password hashing
tests/                 Integration tests
.github/workflows/     Continuous integration
```

## Roadmap

- [x] Phase 1: modernized SQLite schema, registration, authentication, feed, tests
- [ ] Phase 2: FastAPI REST endpoints, session/token authentication, ORM and migrations
- [ ] Phase 3: React + TypeScript frontend
- [ ] Phase 4: comments, likes, search, pagination
- [ ] Phase 5: PostgreSQL, Docker, deployment and security hardening

This is a learning project, not a production authentication system. API authorization, rate limiting, secure session handling and migration tooling are future work.
