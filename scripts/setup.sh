#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"

python3 -m venv --system-site-packages "${PROJECT_DIR}/.venv"
"${PROJECT_DIR}/.venv/bin/python" -m pip install --upgrade pip "setuptools>=68,<80" wheel
"${PROJECT_DIR}/.venv/bin/python" -m pip install -e "${PROJECT_DIR}[dev]"

echo
echo "HOOMAN SIM is ready."
echo "Run: ${PROJECT_DIR}/scripts/run.sh --mode viewer"

