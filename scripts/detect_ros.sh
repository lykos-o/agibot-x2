#!/usr/bin/env bash

# Source the ROS 2 release that matches the host Ubuntu version. This file is
# intended to be sourced by other scripts; it does not change the caller's
# strict-mode settings.
hooman_source_ros() {
  local ubuntu_version="${HOOMAN_UBUNTU_VERSION:-}"
  local distro=""
  local ros_root="${HOOMAN_ROS_ROOT:-/opt/ros}"
  local candidates=()
  local had_nounset=0

  if [[ -z "${ubuntu_version}" && -r /etc/os-release ]]; then
    ubuntu_version="$(. /etc/os-release && printf '%s' "${VERSION_ID:-}")"
  fi

  if [[ -n "${ROS_DISTRO:-}" ]]; then
    candidates+=("${ROS_DISTRO}")
  fi

  case "${ubuntu_version}" in
    22.04) candidates+=(humble jazzy) ;;
    24.04) candidates+=(jazzy humble) ;;
    *) candidates+=(jazzy humble) ;;
  esac

  for distro in "${candidates[@]}"; do
    if [[ -r "${ros_root}/${distro}/setup.bash" ]]; then
      # ROS setup files may inspect unset variables even when the caller uses set -u.
      [[ $- == *u* ]] && had_nounset=1
      set +u
      # shellcheck disable=SC1090
      source "${ros_root}/${distro}/setup.bash"
      if (( had_nounset )); then
        set -u
      fi
      export HOOMAN_ROS_DISTRO="${distro}"
      return 0
    fi
  done

  return 1
}

