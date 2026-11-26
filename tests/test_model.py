from pathlib import Path

import mujoco

from hooman_sim.paths import DEFAULT_WORLD, UPSTREAM_MODEL


def test_project_assets_exist() -> None:
    assert DEFAULT_WORLD.is_file()
    assert UPSTREAM_MODEL.is_file()
    assert Path(UPSTREAM_MODEL.parent / "meshes").is_dir()


def test_x2_model_loads(sim) -> None:
    assert sim.robot.model.nu == 31
    assert len(sim.robot.joint_names) == 31
    assert "left_knee_joint" in sim.robot.joints
    assert "right_wrist_roll_joint" in sim.robot.joints
    assert mujoco.mj_name2id(sim.robot.model, mujoco.mjtObj.mjOBJ_GEOM, "floor") >= 0


def test_lab_contains_interactive_geometry(sim) -> None:
    for geom in ("step_low", "step_high", "slalom_1", "slalom_3", "target_pad"):
        assert mujoco.mj_name2id(sim.robot.model, mujoco.mjtObj.mjOBJ_GEOM, geom) >= 0
