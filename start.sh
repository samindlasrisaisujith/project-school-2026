#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [[ -n "${PYTHON:-}" ]]; then
  PYTHON_BIN="$PYTHON"
elif [[ -x "$ROOT_DIR/app/.venv/bin/python" ]]; then
  PYTHON_BIN="$ROOT_DIR/app/.venv/bin/python"
else
  PYTHON_BIN=python3
fi

exec "$PYTHON_BIN" -m app.run_local "$@"
