#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"

"${PROJECT_DIR}/.venv/bin/python" -m pytest "${PROJECT_DIR}/tests"
"${PROJECT_DIR}/.venv/bin/python" -m ruff check "${PROJECT_DIR}/src" "${PROJECT_DIR}/tests"

