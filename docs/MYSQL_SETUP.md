# Credit Lens passwordless local MySQL setup

Updated 2 December 2026. The local demonstration uses an empty password for `credit_lens_app` on loopback and the `credit_lens` database. The server binds to 127.0.0.1. This configuration implements the requested local demonstration setup.

## Local connection

```text
mysql+pymysql://credit_lens_app:@127.0.0.1:3306/credit_lens?charset=utf8mb4
```

The application defaults to this URL. `.env` and `.env.example` contain no nonempty MySQL password. SQLite is supported for isolated tests. The launcher does not read credentials from another project or prompt for a password.

Using an existing local MySQL administrator connection, run `app/database/setup_passwordless.sql`. It creates/selects the database, initializes the two loopback application accounts with an empty password, and grants SELECT, INSERT, UPDATE, DELETE, CREATE and REFERENCES on `credit_lens.*` only. It does not change the administrator account.

```sh
mysql -u root < app/database/setup_passwordless.sql
app/.venv/bin/python app/setup_database.py
app/.venv/bin/python app/run_local.py --no-browser
```

If your administrator account uses a different authentication method, use that existing administrator connection to run the SQL. The app's own connection remains empty-password. Do not create an anonymous user or change grants outside this database.

Verify the application account directly:

```sh
mysql --no-defaults -h 127.0.0.1 -P 3306 -u credit_lens_app credit_lens -e 'SELECT CURRENT_USER(), DATABASE();'
```

## Tables and consistency

- `credit_lens_assessments`: UUID, hashed browser key, UTC timestamp, model identity and hash.
- `credit_lens_assessment_inputs`: one-to-one PK/FK, exact submitted and validated JSON, searchable amount/income/state.
- `credit_lens_assessment_outputs`: one-to-one PK/FK, complete prediction JSON, final decisions and probabilities.

Each save/update commits all changes together. Errors roll back. Parent deletion cascades to both child rows. Same-UUID retries cannot create duplicate cases. The design and JSON/normalization rationale are in EVALUATION_GUIDE.md.

## CRUD and inspection

Local mode shares records with anyone using this computer. Outside local mode, read/list use the calling browser token and global update/delete are disabled. Browser tokens identify possession rather than authenticated accounts.

```sh
mysql --no-defaults -h 127.0.0.1 -u credit_lens_app credit_lens < app/database/view_records.sql
```

POST creates and saves a scored case; GET lists/reads it; PUT validates and rescores that same UUID; DELETE removes the case and linked rows. Expected errors include 401 invalid key, 404 absent case, 409 conflicting UUID reuse, 422 invalid/nonfinite inputs and 503 unavailable storage.

## Verification

Run the complete suite with `PYTHONDONTWRITEBYTECODE=1 app/.venv/bin/python scripts/run_tests.py`. The total and real MySQL results are recorded in `docs/final-verification.json`; tests use isolated SQLite. The final integration check separately verifies empty-password MySQL CRUD and schema invariants.

If access is denied, ensure the setup SQL was applied to the same local server/port and clear a stale `CREDIT_LENS_DATABASE_URL` shell override before launch. Do not restore old nonempty credentials in this demonstration project.
