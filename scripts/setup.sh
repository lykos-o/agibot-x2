#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"

"${SCRIPT_DIR}/check_system.sh"

python3 -m venv --system-site-packages "${PROJECT_DIR}/.venv"
"${PROJECT_DIR}/.venv/bin/python" -m pip install --upgrade pip "setuptools>=68,<80" wheel
if [[ "${1:-}" == "--dev" ]]; then
  "${PROJECT_DIR}/.venv/bin/python" -m pip install -e "${PROJECT_DIR}[dev]"
else
  "${PROJECT_DIR}/.venv/bin/python" -m pip install -e "${PROJECT_DIR}"
fi

echo
echo "HOOMAN SIM is ready."
echo "Run: ${PROJECT_DIR}/scripts/run.sh --mode gui"

