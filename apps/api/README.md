# ACL Roots API

FastAPI + SQLAlchemy 2 API for the existing ACL roots schema. SQLite is opened in read-only/query-only mode by default; set `DATABASE_URL` to a PostgreSQL SQLAlchemy URL for a PostgreSQL deployment. The API only exposes GET endpoints.

```bash
cd apps/api
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload --host 127.0.0.1 --port 8017
pytest
```

Alembic is configured with a baseline revision for the already-populated schema. Review every future migration before applying it to a data-bearing database.
