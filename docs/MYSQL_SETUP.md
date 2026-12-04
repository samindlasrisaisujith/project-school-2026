# Credit Lens local MySQL setup

The local demonstration uses MySQL on `127.0.0.1:3306`, database `credit_lens`, and user `credit_lens_app` with an empty password and the MySQL 8+/9+ `caching_sha2_password` plugin. The service binds to loopback only. The setup creates both `credit_lens_app`@`127.0.0.1` and `credit_lens_app`@`localhost`, granting each `ALL PRIVILEGES` only on `credit_lens.*`. This is for a trusted local demo, not a network-exposed or production deployment.

## Local connection

```text
mysql+pymysql://credit_lens_app:@127.0.0.1:3306/credit_lens?charset=utf8mb4
```

The application defaults to this URL. `app/.env.example` and the ignored local `app/.env` should contain this same value. The app connector uses the installed PyMySQL driver, which supports the MySQL 8+/9+ `caching_sha2_password` plugin; for this local-demo URL it enforces the empty app-user password. SQLite is supported for isolated tests. MySQL `root` authentication is separate from the application's database account.

Check that the server is running and inspect root's local socket authentication:

```sh
mysqladmin ping
mysql --no-defaults --protocol=socket -u root -Nse 'SELECT VERSION(), @@port; SELECT user, host, plugin FROM mysql.user WHERE user = "root";'
```

In the verified local setup, this passwordless socket login succeeds and root uses `caching_sha2_password`. If your local root account instead requires a password, add `-p` to the following command and enter it at the prompt; do not put the root password in the app configuration:

```sh
mysql --protocol=socket -u root < app/database/setup_passwordless.sql
# If root requires a password:
mysql --protocol=socket -u root -p < app/database/setup_passwordless.sql
```

The script configures only the two loopback `credit_lens_app` accounts and does not change root. Both app accounts use `caching_sha2_password` with an empty password and receive `ALL PRIVILEGES ON credit_lens.*`; no global grants are made.

Set the ignored local `app/.env` to the application connection URL:

```sh
cp app/.env.example app/.env
```

The local `app/.env` is ignored by Git. Never place the MySQL root password there.

Verify the app user over the same TCP host the backend uses, then create the application's tables:

```sh
mysql -h 127.0.0.1 -P 3306 -u credit_lens_app credit_lens -e 'SELECT 1;'
app/.venv/bin/python app/setup_database.py
app/.venv/bin/python app/run_local.py --no-browser
```

If the app login fails, check that the SQL was applied to the same MySQL service and port, that the server has `caching_sha2_password`, and that no stale `CREDIT_LENS_DATABASE_URL` shell variable overrides `app/.env`. The backend connects to `127.0.0.1:3306` using `credit_lens_app`; it does not authenticate as root.

Verify the application account directly:

```sh
mysql --no-defaults -h 127.0.0.1 -P 3306 -u credit_lens_app credit_lens -e 'SELECT CURRENT_USER(), DATABASE();'
```

## Tables and consistency

- `credit_lens_assessments`: UUID, hashed browser key, UTC timestamp, model identity and hash.
- `credit_lens_assessment_inputs`: one-to-one PK/FK, exact submitted and validated JSON, searchable amount/income/state.
- `credit_lens_assessment_outputs`: one-to-one PK/FK, complete prediction JSON, final decisions and probabilities.
- `credit_lens_assessment_revisions`: composite `(assessment_id, revision_number)` key with the submitted/validated inputs and prediction snapshot for each update.

Each save/update commits all changes together. Errors roll back. Parent deletion cascades to child rows. Same-UUID retries cannot create duplicate cases. Each update locks its assessment parent row with `SELECT ... FOR UPDATE` before reading the maximum revision, so concurrent MySQL updates allocate distinct revision numbers. The SQLite concurrency test checks application-level behavior; verify locking with a real MySQL service before relying on deployment concurrency. See [the architecture overview](ARCHITECTURE.md) for the ER diagram and execution flow.

## CRUD and inspection

Local mode shares records with anyone using this computer. Outside local mode, read/list use the calling browser token and global update/delete are disabled. Browser tokens identify possession rather than authenticated accounts.

```sh
mysql --no-defaults -h 127.0.0.1 -P 3306 -u credit_lens_app credit_lens \
  -e 'SELECT a.id, a.created_at, i.loan_amount, i.annual_inc, i.state, o.approval_decision, o.repayment_decision FROM credit_lens_assessments AS a JOIN credit_lens_assessment_inputs AS i ON i.assessment_id = a.id JOIN credit_lens_assessment_outputs AS o ON o.assessment_id = a.id ORDER BY a.created_at DESC LIMIT 20;'
```

POST creates and saves a scored case; GET lists/reads it; PUT validates and rescores that same UUID; DELETE removes the case and linked rows. Expected errors include 401 invalid key, 404 absent case, 409 conflicting UUID reuse, 422 invalid/nonfinite inputs and 503 unavailable storage.

## Pytest verification

From the repository root, run the integration suite with:

```sh
app/.venv/bin/python -m pip install -r app/requirements-dev.txt
app/.venv/bin/python -m pytest -q
```

Tests use isolated SQLite and do not require a live MySQL service. The real MySQL URL is checked only when the app is run against the configured server; the test suite does not claim to verify live MySQL locking or credentials.

If access is denied, ensure the setup SQL was applied to the same local server/port and clear a stale `CREDIT_LENS_DATABASE_URL` shell override before launch. Do not restore old nonempty credentials in this demonstration project.
