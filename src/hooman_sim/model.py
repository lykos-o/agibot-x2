from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

from .paths import DEFAULT_WORLD, require_project_files


@dataclass(frozen=True)
class JointHandle:
    name: str
    joint_id: int
    actuator_id: int
    qpos_index: int
    dof_index: int
    lower: float
    upper: float


class X2Model:
    """Loaded MuJoCo model plus stable name-to-index mappings for the X2."""

    def __init__(self, world_path: Path | str = DEFAULT_WORLD) -> None:
        require_project_files()
        self.world_path = Path(world_path).resolve()
        self.model = mujoco.MjModel.from_xml_path(str(self.world_path))
        self.data = mujoco.MjData(self.model)
        self.joints = self._discover_actuated_joints()
        self.total_mass = float(sum(self.model.body_mass))
        self.floating_joint_id = mujoco.mj_name2id(
            self.model, mujoco.mjtObj.mjOBJ_JOINT, "floating_base_joint"
        )

    def _discover_actuated_joints(self) -> dict[str, JointHandle]:
        handles: dict[str, JointHandle] = {}
        for actuator_id in range(self.model.nu):
            joint_id = int(self.model.actuator_trnid[actuator_id, 0])
            name = mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_JOINT, joint_id)
            if not name:
                continue
            limited = bool(self.model.jnt_limited[joint_id])
            lower, upper = (
                map(float, self.model.jnt_range[joint_id])
                if limited
                else (-float("inf"), float("inf"))
            )
            handles[name] = JointHandle(
                name=name,
                joint_id=joint_id,
                actuator_id=actuator_id,
                qpos_index=int(self.model.jnt_qposadr[joint_id]),
                dof_index=int(self.model.jnt_dofadr[joint_id]),
                lower=lower,
                upper=upper,
            )
        return handles

    @property
    def joint_names(self) -> tuple[str, ...]:
        return tuple(self.joints)

    def joint_positions(self) -> dict[str, float]:
        return {name: float(self.data.qpos[h.qpos_index]) for name, h in self.joints.items()}

    def joint_velocities(self) -> dict[str, float]:
        return {name: float(self.data.qvel[h.dof_index]) for name, h in self.joints.items()}

    def reset(self, pose: dict[str, float] | None = None) -> None:
        mujoco.mj_resetData(self.model, self.data)
        base_qpos = int(self.model.jnt_qposadr[self.floating_joint_id])
        self.data.qpos[base_qpos : base_qpos + 7] = (0.0, 0.0, 0.68, 1.0, 0.0, 0.0, 0.0)
        if pose:
            for name, value in pose.items():
                handle = self.joints.get(name)
                if handle:
                    self.data.qpos[handle.qpos_index] = np.clip(value, handle.lower, handle.upper)
        self.data.qvel[:] = 0.0
        self.data.ctrl[:] = 0.0
        self.data.qfrc_applied[:] = 0.0
        mujoco.mj_forward(self.model, self.data)

    def base_pose(self) -> tuple[np.ndarray, np.ndarray]:
        base_qpos = int(self.model.jnt_qposadr[self.floating_joint_id])
        return (
            self.data.qpos[base_qpos : base_qpos + 3].copy(),
            self.data.qpos[base_qpos + 3 : base_qpos + 7].copy(),
        )

    def base_velocity(self) -> tuple[np.ndarray, np.ndarray]:
        dof = int(self.model.jnt_dofadr[self.floating_joint_id])
        return self.data.qvel[dof : dof + 3].copy(), self.data.qvel[dof + 3 : dof + 6].copy()
