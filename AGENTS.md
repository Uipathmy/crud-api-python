# AGENTS

This repository is a small Flask CRUD API for a `User` resource, backed by Postgres and usually run with Docker Compose.

## Scope

These instructions apply to the entire repository unless a deeper `AGENTS.md` overrides them.

## Stack and Layout

- Application code lives in `app/`.
- Tests live in `tests/`.
- The project uses Flask, Flask-SQLAlchemy, SQLAlchemy 2.x, Psycopg, and Pytest.
- The main API surface is `/health` and `/users`.

## Preferred Workflow

- Prefer the Docker Compose workflow described in `README.md`.
- Typical startup: `docker compose up -d --build`
- Run tests in the container: `docker compose exec api pytest -v`
- Tail logs with `docker compose logs -f api`
- Use the host workflow only if the task specifically calls for it.

## Coding Conventions

- Keep changes small and focused; do not refactor unrelated areas.
- Match the existing style: straightforward Flask route handlers, shared validation helpers, and concise tests.
- Reuse existing validation and error response patterns instead of introducing parallel implementations.
- Preserve JSON error responses for API failures.
- Prefer explicit, readable code over abstraction-heavy patterns.
- Keep comments sparse and high-signal, consistent with the existing codebase.

## API Expectations

- The `User` payload fields are `name`, `age`, and `address`.
- `POST` and `PUT` require all fields.
- `PATCH` must remain partial-update friendly and reject empty bodies.
- Unknown request fields should continue to be rejected.
- Keep route behavior and status codes aligned with `README.md` and `tests/test_users.py`.

## Testing Guidance

- Add or update tests when behavior changes.
- Prefer targeted Pytest runs first, then broader runs if needed.
- If you change request validation, routes, or error handling, update or add API tests.
- Do not “fix” unrelated failing tests as part of a focused task.

## Operational Notes

- The database schema is initialized via `flask --app app init-db` or `AUTO_CREATE_TABLES=1` startup behavior.
- Postgres is exposed on host port `5435` in Docker Compose.
- Avoid introducing schema migration tooling unless the task explicitly requires it.
- The app runs in production with Gunicorn via `wsgi.py`.

## Available Agents

### Explore
- **Purpose:** Fast read-only codebase exploration and Q&A subagent.
- **Best use case:** Finding files, searching for symbols, understanding project structure, and answering questions about repository contents.
- **How to invoke:** Use `runSubagent` with the agent name `Explore`.

## Usage

When working with the repository, you can ask the assistant to run the `Explore` agent for:
- locating files by name or pattern
- searching for code snippets or keywords
- summarizing relevant source files
- identifying definitions, imports, or test coverage

Example:
```json
{
  "prompt": "Find the file that defines the Flask app factory and any route blueprints.",
  "description": "Search repository structure",
  "agentName": "Explore"
}
```

## Notes

This file documents only the available agents for this workspace. If additional agents are added later, update this file accordingly.