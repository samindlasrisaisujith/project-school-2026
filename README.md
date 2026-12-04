# Project School 2026 — Credit Lens

## Live Demo

[Open Credit Lens on GitHub Pages](https://samindlasrisaisujith.github.io/project-school-2026/)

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

Run the browser model, profile persistence, CRUD, revision, backup and input-validation checks with Node.js:

```sh
node --test tests/browser-runtime.test.js
```

### GitHub Pages browser mode

The Pages build deploys `frontend/` at [Credit Lens on GitHub Pages](https://samindlasrisaisujith.github.io/project-school-2026/). It first probes `http://127.0.0.1:8001/health`; when the local FastAPI service is reachable it continues using the existing FastAPI/MySQL API. Otherwise, the generated `frontend/browser_model.js` runs the bundled approval tree and repayment forest in the browser, and saved assessments and revisions stay in that browser profile’s `localStorage`. The browser mode has no server-side backup, so use **Saved assessments → Export records JSON** to keep a portable copy; import merges by assessment ID and replaces matching records. Treat the demo as sample-data-only and never enter sensitive personal or financial information.

To run the same backend locally, follow [Run locally](#run-locally). The root `index.html` is a relative redirect fallback for deployments that publish the repository root instead of the Pages workflow artifact.

## Project structure

This tree lists the version-controlled project files, excluding Git internals, local virtual environments, bytecode caches, local credentials, and raw datasets ignored by `.gitignore`.

```text
project-school-2026/
├── .github/
│   └── workflows/
│       └── pages.yml
├── app/
│   ├── .env.example
│   ├── .gitignore
│   ├── .python-version
│   ├── database.py
│   ├── database/
│   │   ├── schema.sql
│   │   └── setup_passwordless.sql
│   ├── decision_policy.py
│   ├── inference.py
│   ├── main.py
│   ├── requirements-dev.txt
│   ├── requirements.txt
│   ├── run_local.py
│   └── setup_database.py
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ML_TRAINING.md
│   └── MYSQL_SETUP.md
├── frontend/
│   ├── assets/
│   │   └── workplace.jpg
│   ├── browser-runtime.js
│   ├── browser_model.js
│   ├── field-copy.js
│   ├── index.html
│   ├── lending-club-app.js
│   ├── lending-club.css
│   ├── profile-import.js
│   └── repayment-planner.js
├── models/
│   ├── example_input.json
│   ├── export_browser_model.py
│   ├── metrics.json
│   ├── model.pkl
│   ├── requirements.txt
│   └── train_and_evaluate.py
├── tests/
│   ├── browser-runtime.test.js
│   └── test_integration.py
├── .gitignore
├── README.md
└── index.html
```

### Folder-by-folder breakdown

- **`.github/workflows/`** — `pages.yml` publishes the static `frontend/` directory to GitHub Pages on pushes to `main` and on manual workflow dispatch.
- **`app/`** — `main.py` defines FastAPI prediction, scenario, assessment, and revision endpoints; it selects the model and persistence implementations. `inference.py` applies the stored model preprocessing and combines the approval and repayment estimates. `decision_policy.py` enforces the rule that repayment approval requires loan approval. `database.py` provides SQLite test storage and MySQL persistence, including revision allocation; `database/schema.sql` defines tables and indexes, while `database/setup_passwordless.sql` creates the local database and least-scope application account. `run_local.py` starts the local service, and `setup_database.py` initializes its schema. `requirements.txt` lists runtime packages, `requirements-dev.txt` adds test tools, `.python-version` records the intended interpreter, `.env.example` documents local configuration without secrets, and `.gitignore` excludes local app artifacts.
- **`docs/`** — `ARCHITECTURE.md` documents the system, data relationships, end-to-end flow, stakeholder evaluation template, and prioritized roadmap. `ML_TRAINING.md` explains dataset acquisition, prepared CSV schema, reproducible training/evaluation, metrics, and missed-default cost. `MYSQL_SETUP.md` documents local MySQL installation and configuration.
- **`frontend/`** — `index.html` is the responsive assessment interface and loads Tailwind, Lucide, styles, helpers, and the app. `lending-club-app.js` manages navigation, API discovery, forms, results, assessment history, scenarios, and the repayment planner. `lending-club.css` defines the fintech theme and responsive/accessibility styling. `browser_model.js` is generated from `models/model.pkl` and runs the same decision tree and forest in static browser mode; regenerate it with `app/.venv/bin/python models/export_browser_model.py`. `browser-runtime.js` provides browser-mode schema, prediction, assessment/revision CRUD, JSON backup, and localStorage persistence. `field-copy.js` supplies field labels, explanations and choices; `profile-import.js` validates and maps simplified/full profiles; `repayment-planner.js` calculates repayment schedules and budget comparisons; `assets/workplace.jpg` is the interface’s decorative workspace image.
- **`models/`** — `model.pkl` is the bundled serving artifact; `metrics.json` contains its recorded evaluation results; `example_input.json` is the shared complete example profile. `train_and_evaluate.py` trains and evaluates candidate estimators from a prepared dataset without committing raw archives, while `requirements.txt` lists training/export dependencies. `export_browser_model.py` serializes preprocessing, feature order, thresholds, probabilities, tree structures and evaluation metadata for browser parity.
- **`tests/`** — `test_integration.py` exercises the FastAPI endpoints, saved-assessment behavior, revision concurrency, scenario comparisons, planner calculations, and helper scripts. `browser-runtime.test.js` checks full and simplified model probability parity, browser-storage CRUD and revision sequences, JSON export/import, and profile validation.
- **Root entry files** — `.gitignore` excludes virtual environments, credentials, local databases, caches, and raw/large training data. `README.md` is the main runbook and project index. `index.html` redirects relatively to `frontend/` when Pages is configured to publish the repository root.

The deployed GitHub Pages site uses paths relative to `frontend/`, so it works both at the project URL above and when the frontend artifact is deployed at the Pages site root.
