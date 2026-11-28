#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
LOG_DIR="${PROJECT_DIR}/.logs"
LOG_FILE="${LOG_DIR}/launcher.log"
mkdir -p "${LOG_DIR}"

show_info() {
  if command -v zenity >/dev/null 2>&1; then
    zenity --info --title="AGIBOT X2 Simulator" --width=460 --text="$1"
  else
    printf '%s\n' "$1"
  fi
}

show_error() {
  if command -v zenity >/dev/null 2>&1; then
    zenity --error --title="AGIBOT X2 Simulator" --width=560 --text="$1"
  else
    printf 'ERROR: %s\n' "$1" >&2
  fi
}

if ! "${SCRIPT_DIR}/check_system.sh" >"${LOG_FILE}" 2>&1; then
  show_error "This computer is missing a required package.\n\n$(tail -n 12 "${LOG_FILE}")"
  exit 2
fi

if [[ ! -x "${PROJECT_DIR}/.venv/bin/python" ]]; then
  show_info "First launch only: the simulator will now create its local Python environment. This can take a few minutes."
  if ! "${SCRIPT_DIR}/setup.sh" >>"${LOG_FILE}" 2>&1; then
    show_error "Setup failed.\n\n$(tail -n 16 "${LOG_FILE}")"
    exit 2
  fi
fi

if ! "${SCRIPT_DIR}/run.sh" --mode gui >>"${LOG_FILE}" 2>&1; then
  show_error "The simulator stopped with an error.\n\n$(tail -n 16 "${LOG_FILE}")"
  exit 1
fi

