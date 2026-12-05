# Credit Lens — Code Execution and Viva Guide

This guide describes the checked-in implementation. It is a study aid; be ready
to explain the code yourself and demonstrate it with sample data. Credit Lens is
an educational prototype, not a production lending decision service.

## 1. End-to-end execution flow

### Startup and discovery

1. `./start.sh` starts `app/run_local.py`, which serves the FastAPI app on
   `127.0.0.1:8001`.
2. `app/api/main.py` loads `models/model.pkl`, reads its feature contract, creates
   dynamic Pydantic input validation, and creates the `AssessmentStore`.
3. The UI in `frontend/lending-club-app.js` checks `/health` and requests
   `/schema`, `/metrics`, and `/example` as needed. The schema drives the form
   and identifies required/optional fields.
4. `GET /health` reports loaded models and persistence status. It does not create
   database tables. Run `scripts/setup_database.py` explicitly to initialize storage.

### Prediction

1. The browser submits applicant fields as JSON to `POST /predict` for
   prediction-only use, or `POST /api/assessments` to predict and save.
2. FastAPI rejects unknown fields, booleans in numeric fields, invalid ranges,
   non-finite numeric values, and invalid categories. Category values are
   normalized to the bundle's canonical choices.
3. `app/ml/inference.py` builds feature vectors from the model bundle. For the
   repayment model it applies the stored missing-value medians, caps, log
   transforms, and category encoding as configured in the artifact.
4. The bundled approval `DecisionTreeClassifier` and repayment-risk
   `RandomForestClassifier` return probabilities. Each is compared with its own
   stored threshold.
5. `app/ml/decision_policy.py` applies the explicit policy: final repayment “Yes”
   requires approval “Yes”. Raw model decisions are preserved as
   `model_decisions`; probabilities are not changed.
6. The API returns decisions, probabilities, thresholds, imputed fields, and
   numeric fields outside the training range where relevant.

### Persisting and revising an assessment

1. The saved-assessment route validates and scores the profile, then calls
   `AssessmentStore.save` in `app/db/store.py`.
2. The browser supplies an `X-Client-Token`; the server stores its SHA-256 hash
   (`client_token_hash`), not the raw token. In owner-scoped mode, reads use this
   hash. Local shared-record management is a separate explicitly configured
   mode.
3. A new assessment inserts a parent row, an input row, an output row, and
   revision number 1. Related operations are transactional.
4. `GET /api/assessments` lists records; `GET /api/assessments/{id}` loads one.
   In configured shared-record demo mode, `PUT /api/assessments/{id}` validates,
   rescores, updates current input/output, and appends a numbered revision;
   `DELETE` removes the record and cascades to children. Update, delete, and
   revision-history routes are disabled outside shared-record mode.
5. `GET /api/assessments/{id}/revisions` returns snapshots in descending
   revision order. For MySQL, updates lock the assessment parent row before
   allocating `MAX(revision_number) + 1`, serializing concurrent revision
   allocation for the same assessment.

### Browser-only deployment mode

GitHub Pages publishes `frontend/`. The frontend checks for the local API; if
unavailable, `frontend/browser_model.js` runs the exported models and
`frontend/browser-runtime.js` provides prediction and record operations backed
by that browser profile's `localStorage`. This is not SQLite and is not
server-synchronized. Export browser records for a portable backup.

## 2. Key files and module responsibilities

### Backend and database

| File | Responsibility |
|---|---|
| `start.sh` | Root launcher; selects `app/.venv` when present and starts `app.run_local` |
| `app/run_local.py` | Prepares MySQL storage and starts Uvicorn at `app.api.main:app` |
| `app/api/main.py` | FastAPI app factory, model contract loading, validation, CORS, error handlers, health/metrics/schema/example, prediction and assessment routes, optional dashboard serving |
| `app/ml/inference.py` | Feature vector construction, artifact-configured preprocessing, model probability calculation, range/missing-field reporting |
| `app/ml/decision_policy.py` | Approval-dependent final repayment decision; preserves underlying model decisions and probabilities |
| `app/db/store.py` | SQLAlchemy metadata and `AssessmentStore`; MySQL/SQLite support, transactional save/update/delete, owner scoping, and revision history |
| `app/db/schema.sql` | Explicit MySQL DDL for the four tables, indexes, keys, and cascade relationships |
| `app/db/setup_passwordless.sql` | Local MySQL database/account setup for the demo |
| `scripts/setup_database.py` | Explicit database schema initialization |
| `app/run_local.py` | Local application launcher |
| `app/requirements.txt` | Runtime Python dependencies |
| `app/requirements-dev.txt` | Test dependencies layered on runtime dependencies |
| `app/.env.example` | Example local environment configuration; no real credentials |

### Frontend

| File | Responsibility |
|---|---|
| `frontend/index.html` | UI structure, navigation, assessment/scenario/planner/history/about views |
| `frontend/lending-club-app.js` | API discovery, forms, navigation, result rendering, comparisons, saved-record UI and revisions |
| `frontend/lending-club.css` | Responsive visual styles, focus states, reduced-motion behavior |
| `frontend/field-copy.js` | Field labels, descriptions, and choices |
| `frontend/profile-import.js` | Import mapping and preservation of additional known profile fields |
| `frontend/repayment-planner.js` | Fixed-rate payment, term comparison, and optional budget calculations |
| `frontend/browser-runtime.js` | API-compatible static-mode validation, prediction, CRUD, revisions, JSON backup, localStorage |
| `frontend/browser_model.js` | Generated browser representation of the bundled model; regenerate with the documented export script |
| `frontend/assets/workplace.jpg` | Decorative interface image |

### Models, docs, and tests

| File | Responsibility |
|---|---|
| `models/model.pkl` | Bundled serving estimators, features, preprocessing, thresholds, and metadata |
| `models/metrics.json` | Recorded validation/test metrics, provenance, protocol, and limitations |
| `models/example_input.json` | Shared sample profile and expected outputs used by tests/demo |
| `scripts/train_and_evaluate.py` | Candidate estimator training/evaluation workflow using a prepared CSV |
| `scripts/export_browser_model.py` | Exports model structures and metadata for browser parity |
| `models/requirements.txt` | Model-training/export dependencies |
| `docs/ARCHITECTURE.md` | Architecture, data relationships, operational boundaries, evaluation caveats, roadmap |
| `docs/ML_TRAINING.md` | Training data schema, evaluation, threshold and missed-default cost guidance |
| `docs/MYSQL_SETUP.md` | MySQL setup documentation |
| `docs/PROJECT9_PRESENTATION.md` | Slide outline and presenter notes for Project 9 |
| `tests/test_integration.py` | FastAPI/API, data persistence, revision, scenario, planner, and training workflow tests |
| `tests/browser-runtime.test.js` | Browser model parity, browser record/revision, import/export, and validation tests |
| `.github/workflows/test.yml` | CI setup for MySQL, Python tests, and browser tests |
| `.github/workflows/pages.yml` | GitHub Pages deployment of `frontend/` |
| `README.md` | Setup, test, training, deployment, and repository overview |
| `index.html` | Root-relative redirect fallback to `frontend/` |

## 3. Schema at a glance

| Table | Key design |
|---|---|
| `credit_lens_assessments` | Primary key `id`; owner-token hash; creation time; model ID and artifact SHA-256 |
| `credit_lens_assessment_inputs` | Primary/foreign key `assessment_id`; submitted and validated JSON; selected searchable fields |
| `credit_lens_assessment_outputs` | Primary/foreign key `assessment_id`; prediction JSON, decisions, probabilities |
| `credit_lens_assessment_revisions` | Composite primary key `(assessment_id, revision_number)`; immutable input/output snapshot per revision |

Input/output are one-to-one children of an assessment; revisions are one-to-many.
All child foreign keys cascade on parent deletion. The DDL is represented in
`app/db/schema.sql` and SQLAlchemy metadata in `app/db/store.py`.

## 4. Likely faculty viva questions

### 1. What problem does Credit Lens address?

It presents historical approval and repayment-risk estimates as separate
questions, with scenario comparison and repayment planning. It is an educational
exploration tool, not a lender's eligibility or decision system.

### 2. Why are approval and repayment modeled separately?

Approval labels describe whether applications were accepted. Repayment outcomes
are only observed for issued loans with resolved outcomes. They have different
populations and targets, so one model cannot honestly answer both questions.

### 3. Which algorithms are actually used?

The serving bundle records a Decision Tree for approval and a Random Forest for
repayment risk. `scripts/train_and_evaluate.py` imports
`DecisionTreeClassifier` and `RandomForestClassifier`. These are established
algorithms; the project contribution is their integrated workflow and supporting
tools, not a new algorithm.

### 4. What happens when a profile is submitted?

FastAPI validates the JSON against a Pydantic model built from the bundle's
feature contract. `app/ml/inference.py` prepares each model's features, obtains
probabilities, applies the stored thresholds, and returns the results with
imputation/range context. The decision policy then gates final repayment “Yes”
on approval “Yes”.

### 5. How are missing fields handled?

The API permits optional fields and reports missing repayment-model inputs. The
repayment preprocessing stored in the artifact substitutes training medians for
missing numeric values and applies its configured categorical handling. The
project exposes missing-field information rather than implying those values
were provided.

### 6. What is the difference between a probability and a decision?

A probability is a model score from 0 to 1. A decision compares that score with
the model's stored threshold. Approval and default-risk use separate thresholds;
the application policy can further change the final repayment decision without
changing the underlying probabilities.

### 7. Why is accuracy not enough to judge the repayment model?

Default is a minority class, so a model can achieve high accuracy by predicting
“no default” for almost everyone. The recorded test metrics show 80.20% accuracy
but only 2.87% default recall: it detects 384 of 13,386 defaults and misses
13,002. Balanced accuracy, precision/recall, calibration, costs, and subgroup
performance matter too.

### 8. What does the database store, and why four tables?

The parent table holds assessment identity and model provenance. Separate
one-to-one input and output tables store applicant details and results.
Revisions are separate immutable snapshots with a composite assessment/revision
key. This separates record identity, inputs, results, and history while
enforcing relationships through foreign keys.

### 9. How are concurrent revisions kept unique?

For MySQL, update logic locks the assessment parent row using `SELECT ... FOR
UPDATE`, reads the current maximum revision, and inserts the next number within
the transaction. A test checks the MySQL lock query; integration tests exercise
concurrent update behavior with SQLite. The SQLite test does not itself prove
InnoDB behavior.

### 10. How is saved-record ownership handled?

In owner-scoped API mode, requests use a random client token in
`X-Client-Token`. The backend hashes it with SHA-256 and stores/queries the hash,
not the raw token. Shared management is only enabled for the configured local
demo mode. This is not a replacement for authenticated multi-user identity in a
production service.

### 11. What happens when the backend is unavailable on GitHub Pages?

The frontend falls back to the bundled `browser_model.js` and
`browser-runtime.js`. Static-mode records are saved in that browser profile's
localStorage and can be exported/imported as JSON; they are not synchronized to
the backend or stored in SQLite.

### 12. What do scenario comparison and the repayment planner do?

Scenario comparison submits hypothetical input profiles for independent
predictions; it does not save or update assessment records. The planner uses
fixed-rate amortization arithmetic in the browser, can compare terms, and can
show budget context. It is separate from the ML models and does not send budget
inputs to the API.

### 13. How do you validate the application?

`tests/test_integration.py` exercises API predictions, validation, CRUD,
revisions, concurrency, scenario behavior, planner calculations, and the
training script. `tests/browser-runtime.test.js` checks browser-model probability
parity, CRUD/revisions, backups, and input validation. CI also provisions MySQL,
initializes its schema, and runs both suites.

### 14. What are the most important limitations?

The data is historical Lending Club data, the repayment model's recorded default
recall is very low, and the test cohorts were inspected during prior experiments
according to `models/metrics.json`. The results are not fresh independent
validation, current lender behavior, or proof of suitability for another
population. The app must not be used to make real lending decisions.

### 15. What would you improve next?

The documented roadmap prioritizes fresh chronological validation, selecting
thresholds with stakeholder-defined costs, calibration and subgroup analysis,
and data provenance. Operational improvements include migrations, authenticated
multi-user access, backup/retention policies, real MySQL concurrency tests,
accessibility verification, and performance/load testing.

## 5. Demo and test commands

Run the local backend following the setup in `README.md`. From the repository
root, the documented test commands are:

```sh
app/.venv/bin/python -m pytest -p no:cacheprovider -q
node --test tests/browser-runtime.test.js
```

The Python suite uses SQLite fixtures and does not require MySQL. For
deployment-specific schema and InnoDB behavior, follow `docs/MYSQL_SETUP.md` and
the MySQL service setup in `.github/workflows/test.yml`.
