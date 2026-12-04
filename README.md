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

The bundled `models/model.pkl` is sufficient to run predictions; raw training datasets are not included. Do not expose this local demonstration on a public network. Keep real credentials in the untracked `.env` file and never commit it.

## Training and evaluation

Raw Lending Club CSV archives are not included. The reproducible candidate-training workflow, required prepared-CSV schema, metrics and missed-default cost analysis are documented in [ML training](docs/ML_TRAINING.md). The script uses a seeded bounded sample; the command below writes candidate outputs to `/tmp` (its default `training-output/` directory is ignored by Git):

```sh
python3.12 models/train_and_evaluate.py --csv /path/to/prepared_lending_club.csv \
  --output-dir /tmp/credit-lens-training
```

Candidate artifacts are research outputs and are not drop-in replacements for the bundled serving model. See [the technical overview](docs/ARCHITECTURE.md) for architecture, persistence relationships, the end-to-end flow, an evaluation template and the prioritized roadmap.

## Automated tests

Install the test dependencies into the app environment, then run the pytest integration suite from the repository root:

```sh
app/.venv/bin/python -m pip install -r app/requirements-dev.txt
app/.venv/bin/python -m pytest -q
```

The suite exercises the FastAPI endpoints and SQLite-backed saved-assessment/revision flows without requiring MySQL. Node.js is needed for the repayment planner and profile-import helper tests; those tests are skipped when Node.js is unavailable. The revision concurrency test checks application-level concurrent writes; run the MySQL setup in [MySQL setup](docs/MYSQL_SETUP.md) for deployment-specific validation of InnoDB locking.
