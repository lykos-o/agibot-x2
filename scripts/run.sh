#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"

if [[ -f /opt/ros/jazzy/setup.bash ]]; then
  # shellcheck disable=SC1091
  set +u
  source /opt/ros/jazzy/setup.bash
  set -u
fi

if [[ ! -x "${PROJECT_DIR}/.venv/bin/python" ]]; then
  echo "Missing project environment. Run ${PROJECT_DIR}/scripts/setup.sh first." >&2
  exit 2
fi

if [[ "${HOOMAN_SOFTWARE_RENDERING:-1}" == "1" ]]; then
  export LIBGL_ALWAYS_SOFTWARE=1
fi

exec "${PROJECT_DIR}/.venv/bin/python" -m hooman_sim "$@"

