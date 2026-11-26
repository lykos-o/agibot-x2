from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WORLD = PROJECT_ROOT / "assets" / "worlds" / "hooman_lab.xml"
UPSTREAM_MODEL = PROJECT_ROOT / "third_party" / "agibot_x2_urdf" / "X2_URDF-v1.3.0" / "x2_ultra.xml"


def require_project_files() -> None:
    """Raise a useful error when a partial clone is missing large model assets."""
    missing = [path for path in (DEFAULT_WORLD, UPSTREAM_MODEL) if not path.is_file()]
    if missing:
        formatted = "\n".join(f"  - {path}" for path in missing)
        raise FileNotFoundError(f"HOOMAN SIM is missing required project files:\n{formatted}")
