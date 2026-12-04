"""Create Credit Lens tables in the database selected by the environment."""

from pathlib import Path
import sys

from database import AssessmentStore, StorageUnavailable, TABLE_NAMES


def main() -> int:
    try:
        from dotenv import load_dotenv
    except ImportError:
        load_dotenv = None
    if load_dotenv is not None:
        load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
    store = AssessmentStore()
    try:
        if not store.configured:
            print("Set CREDIT_LENS_DATABASE_URL before running database setup.", file=sys.stderr)
            return 1
        store.create_tables()
    except StorageUnavailable:
        print("Database setup failed. Check the connection, selected database, and CREATE/REFERENCES permissions.", file=sys.stderr)
        return 1
    finally:
        store.close()
    print("Credit Lens database tables are ready:")
    for name in TABLE_NAMES:
        print("- " + name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
