from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DETECT_SCRIPT = PROJECT_ROOT / "scripts" / "detect_ros.sh"


@pytest.mark.parametrize(
    ("ubuntu_version", "expected"),
    [("22.04", "humble"), ("24.04", "jazzy")],
)
def test_ros_release_matches_ubuntu(tmp_path: Path, ubuntu_version: str, expected: str) -> None:
    for distro in ("humble", "jazzy"):
        setup = tmp_path / distro / "setup.bash"
        setup.parent.mkdir()
        setup.write_text("# test setup\n", encoding="utf-8")

    env = {
        **os.environ,
        "ROS_DISTRO": "",
        "HOOMAN_UBUNTU_VERSION": ubuntu_version,
        "HOOMAN_ROS_ROOT": str(tmp_path),
    }
    result = subprocess.run(
        [
            "bash",
            "-c",
            f'source "{DETECT_SCRIPT}"; hooman_source_ros; printf "%s" "$HOOMAN_ROS_DISTRO"',
        ],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    assert result.stdout == expected


def test_existing_ros_distro_takes_priority(tmp_path: Path) -> None:
    setup = tmp_path / "humble" / "setup.bash"
    setup.parent.mkdir()
    setup.write_text("# test setup\n", encoding="utf-8")
    env = {
        **os.environ,
        "ROS_DISTRO": "humble",
        "HOOMAN_UBUNTU_VERSION": "24.04",
        "HOOMAN_ROS_ROOT": str(tmp_path),
    }
    result = subprocess.run(
        [
            "bash",
            "-c",
            f'source "{DETECT_SCRIPT}"; hooman_source_ros; printf "%s" "$HOOMAN_ROS_DISTRO"',
        ],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    assert result.stdout == "humble"
