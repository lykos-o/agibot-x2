#!/usr/bin/env bash
set -euo pipefail

errors=0
ubuntu_version="unknown"
ubuntu_name="Unknown Linux"

if [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  source /etc/os-release
  ubuntu_version="${VERSION_ID:-unknown}"
  ubuntu_name="${PRETTY_NAME:-Unknown Linux}"
fi

echo "System: ${ubuntu_name}"
case "${ubuntu_version}" in
  22.04|24.04)
    echo "Ubuntu compatibility: supported"
    ;;
  *)
    echo "Ubuntu compatibility: untested (supported releases are 22.04 and 24.04)" >&2
    ;;
esac

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 is not installed." >&2
  errors=1
elif ! python3 -c 'import sys; raise SystemExit(sys.version_info < (3, 10))'; then
  echo "ERROR: Python 3.10 or newer is required." >&2
  errors=1
else
  echo "Python: $(python3 --version 2>&1)"
fi

if ! python3 -c 'import venv' >/dev/null 2>&1; then
  echo "ERROR: Python venv support is missing." >&2
  echo "Install it with: sudo apt install python3-venv" >&2
  errors=1
fi

if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
  echo "ERROR: Tkinter is missing." >&2
  echo "Install it with: sudo apt install python3-tk" >&2
  errors=1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${SCRIPT_DIR}/detect_ros.sh"
if hooman_source_ros; then
  echo "ROS 2: ${HOOMAN_ROS_DISTRO}"
else
  echo "ROS 2: not installed (optional for the viewer; required for ROS topics)"
fi

exit "${errors}"

