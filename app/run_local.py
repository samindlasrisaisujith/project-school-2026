"""Start the local Credit Lens application with MySQL storage."""

import argparse
import json
import os
from pathlib import Path
import sys
from threading import Thread
import time
import urllib.request
import webbrowser

from dotenv import load_dotenv
from sqlalchemy.exc import SQLAlchemyError
import uvicorn

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db.store import AssessmentStore, StorageUnavailable, resolve_database_url

APPLICATION_ID = 'credit-lens-sdcfinal'


def running_application(url):
    try:
        with urllib.request.urlopen(url + 'health', timeout=2) as response:
            health = json.load(response)
        if isinstance(health, dict) and health.get('application_id') == APPLICATION_ID:
            return health
    except (OSError, ValueError):
        pass
    return None


def open_when_ready(url):
    for _ in range(50):
        try:
            with urllib.request.urlopen(url + 'health', timeout=1) as response:
                if response.status == 200:
                    webbrowser.open(url)
                    return
        except OSError:
            time.sleep(0.2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8001)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error('Choose a port between 1 and 65535.')
    url = f'http://127.0.0.1:{args.port}/'
    running = running_application(url)
    if running is not None:
        if running.get('persistence', {}).get('available'):
            print('Credit Lens is already running: ' + url)
            if not args.no_browser:
                webbrowser.open(url)
            return 0
        print('Credit Lens is already running on this port, but saving is unavailable. Restart that server or choose another --port.', file=sys.stderr)
        return 1
    load_dotenv(ROOT / '.env', override=False)
    try:
        os.environ['CREDIT_LENS_DATABASE_URL'] = resolve_database_url()
    except (SQLAlchemyError, TypeError, ValueError):
        print('Invalid database configuration. Use the local passwordless MySQL URL in .env.example.', file=sys.stderr)
        return 1
    store = AssessmentStore()
    try:
        store.create_tables()
    except StorageUnavailable:
        print('Could not prepare MySQL storage. Check the connection and see ../docs/MYSQL_SETUP.md.', file=sys.stderr)
        return 1
    finally:
        store.close()
    os.chdir(ROOT)
    os.environ['CREDIT_LENS_SHARED_RECORDS'] = 'local-demo'
    os.environ['CREDIT_LENS_LOCAL_ORIGIN'] = f'http://127.0.0.1:{args.port}'
    print('Credit Lens: ' + url)
    print('Press Control-C to stop the application.')
    if not args.no_browser:
        Thread(target=open_when_ready, args=(url,), daemon=True).start()
    uvicorn.run('app.api.main:app', host='127.0.0.1', port=args.port)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
