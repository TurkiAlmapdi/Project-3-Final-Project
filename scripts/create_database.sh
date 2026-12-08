#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PIPENV_VENV_IN_PROJECT=1
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
pipenv run python src/database_admin.py create "$@"
