# Project School 2026 — Credit Lens

Credit Lens is a local FastAPI application with a browser frontend, a bundled trained model, and MySQL-backed saved assessments.

## Requirements

- Python 3.12
- MySQL on the same machine

## Run locally

From the repository root:

```sh
mysql -u root < app/database/setup_passwordless.sql
cd app
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python run_local.py
```

The SQL setup creates the `credit_lens` database and a loopback-only application account. If your MySQL administrator uses another login, run the SQL with that administrator account. The application opens at http://127.0.0.1:8001/.

For another MySQL configuration, set `CREDIT_LENS_DATABASE_URL` in `app/.env` to the connection URL for an existing database. The launcher creates the application tables on startup. See [MySQL setup](docs/MYSQL_SETUP.md) for details.

The bundled `models/model.pkl` is sufficient to run predictions; training datasets and retraining materials are not included. Do not expose this local demonstration on a public network. Keep real credentials in the untracked `.env` file and never commit it.
