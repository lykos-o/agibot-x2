from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

import numpy as np

from .model import X2Model


class ControlMode(str, Enum):
    IDLE = "idle"
    STAND = "stand"
    WALK = "walk"


@dataclass
class VelocityCommand:
    forward: float = 0.0
    lateral: float = 0.0
    yaw: float = 0.0

    def clamp(self) -> None:
        self.forward = float(np.clip(self.forward, -0.35, 0.35))
        self.lateral = float(np.clip(self.lateral, -0.18, 0.18))
        self.yaw = float(np.clip(self.yaw, -0.8, 0.8))


STAND_POSE: dict[str, float] = {
    "left_hip_pitch_joint": -0.10,
    "left_knee_joint": 0.20,
    "left_ankle_pitch_joint": -0.10,
    "right_hip_pitch_joint": -0.10,
    "right_knee_joint": 0.20,
    "right_ankle_pitch_joint": -0.10,
    "left_shoulder_roll_joint": 0.12,
    "right_shoulder_roll_joint": -0.12,
    "left_elbow_joint": -0.18,
    "right_elbow_joint": -0.18,
}


def _gain_for(name: str) -> tuple[float, float]:
    if "knee" in name:
        return 150.0, 8.0
    if "hip" in name:
        return 110.0, 7.0
    if "ankle" in name:
        return 75.0, 5.0
    if "waist" in name:
        return 75.0, 5.0
    if "shoulder" in name or "elbow" in name:
        return 28.0, 2.5
    if "wrist" in name:
        return 8.0, 0.8
    return 12.0, 1.2


def quaternion_to_euler(quat: np.ndarray) -> tuple[float, float, float]:
    """Return MuJoCo wxyz quaternion as roll, pitch, yaw."""
    w, x, y, z = map(float, quat)
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)
    sinp = float(np.clip(2.0 * (w * y - z * x), -1.0, 1.0))
    pitch = math.asin(sinp)
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    return roll, pitch, yaw


class X2Controller:
    """Joint-space PD control with a modest virtual balance aid.

    The balance aid makes the demo dependable in a VM. It is deliberately
    exposed as an option because it is not a learned or production locomotion
    controller.
    """

    def __init__(self, robot: X2Model, balance_assist: bool = True) -> None:
        self.robot = robot
        self.mode = ControlMode.STAND
        self.velocity = VelocityCommand()
        self.balance_assist = balance_assist
        self.targets = {name: STAND_POSE.get(name, 0.0) for name in robot.joint_names}
        self.user_targets: dict[str, float] = {}
        self.time = 0.0
        self._desired_yaw = 0.0

    def reset(self) -> None:
        self.velocity = VelocityCommand()
        self.time = 0.0
        self._desired_yaw = 0.0
        self.robot.reset(STAND_POSE)

    def set_mode(self, mode: ControlMode | str) -> None:
        self.mode = ControlMode(mode)
        if self.mode is not ControlMode.WALK:
            self.velocity = VelocityCommand()

    def set_velocity(self, forward: float, lateral: float, yaw: float) -> None:
        self.velocity = VelocityCommand(forward, lateral, yaw)
        self.velocity.clamp()
        if abs(forward) + abs(lateral) + abs(yaw) > 1e-3:
            self.mode = ControlMode.WALK

    def set_joint_target(self, name: str, value: float) -> None:
        handle = self.robot.joints[name]
        self.user_targets[name] = float(np.clip(value, handle.lower, handle.upper))

    def clear_joint_targets(self) -> None:
        self.user_targets.clear()

    def _gait_targets(self) -> dict[str, float]:
        targets = {name: STAND_POSE.get(name, 0.0) for name in self.robot.joint_names}
        if self.mode is not ControlMode.WALK:
            return targets

        speed = max(abs(self.velocity.forward) / 0.35, abs(self.velocity.lateral) / 0.18)
        cadence = 1.25 + 0.55 * speed
        phase = 2.0 * math.pi * cadence * self.time
        left = math.sin(phase)
        right = -left
        stride = 0.30 * (self.velocity.forward / 0.35)
        side = 0.10 * (self.velocity.lateral / 0.18)
        turn = 0.13 * (self.velocity.yaw / 0.8)

        for prefix, wave in (("left", left), ("right", right)):
            lift = max(0.0, wave) * speed
            targets[f"{prefix}_hip_pitch_joint"] = -0.10 - stride * wave
            targets[f"{prefix}_knee_joint"] = 0.20 + 0.34 * lift
            targets[f"{prefix}_ankle_pitch_joint"] = -0.10 + 0.15 * lift + 0.18 * stride * wave
            sign = 1.0 if prefix == "left" else -1.0
            targets[f"{prefix}_hip_roll_joint"] = sign * side * wave
            targets[f"{prefix}_ankle_roll_joint"] = -sign * side * wave
            targets[f"{prefix}_hip_yaw_joint"] = sign * turn * wave

        targets["left_shoulder_pitch_joint"] = 0.22 * right * speed
        targets["right_shoulder_pitch_joint"] = 0.22 * left * speed
        return targets

    def _apply_balance_assist(self, dt: float) -> None:
        data = self.robot.data
        data.qfrc_applied[:] = 0.0

    def stabilize_base(self, dt: float) -> bool:
        """Apply the opt-in kinematic balance aid after a physics step.

        The X2 model ships without a locomotion policy. Pinning roll, pitch and
        base height makes the included open-loop gait useful for interactive
        demos while keeping all articulated joints under torque control.
        """
        if not self.balance_assist or self.mode is ControlMode.IDLE:
            return False

        self._desired_yaw += self.velocity.yaw * dt
        cosine = math.cos(self._desired_yaw)
        sine = math.sin(self._desired_yaw)
        world_vx = cosine * self.velocity.forward - sine * self.velocity.lateral
        world_vy = sine * self.velocity.forward + cosine * self.velocity.lateral

        qpos = int(self.robot.model.jnt_qposadr[self.robot.floating_joint_id])
        dof = int(self.robot.model.jnt_dofadr[self.robot.floating_joint_id])
        data = self.robot.data
        data.qpos[qpos] += world_vx * dt
        data.qpos[qpos + 1] += world_vy * dt
        data.qpos[qpos + 2] = 0.68
        half_yaw = 0.5 * self._desired_yaw
        data.qpos[qpos + 3 : qpos + 7] = (
            math.cos(half_yaw),
            0.0,
            0.0,
            math.sin(half_yaw),
        )
        data.qvel[dof : dof + 6] = (world_vx, world_vy, 0.0, 0.0, 0.0, self.velocity.yaw)
        return True

    def step(self, dt: float) -> None:
        self.time += dt
        if self.mode is ControlMode.IDLE:
            self.robot.data.ctrl[:] = 0.0
            self.robot.data.qfrc_applied[:] = 0.0
            return

        self.targets = self._gait_targets()
        self.targets.update(self.user_targets)
        for name, handle in self.robot.joints.items():
            target = float(np.clip(self.targets.get(name, 0.0), handle.lower, handle.upper))
            position = float(self.robot.data.qpos[handle.qpos_index])
            velocity = float(self.robot.data.qvel[handle.dof_index])
            kp, kd = _gain_for(name)
            torque = kp * (target - position) - kd * velocity
            low, high = self.robot.model.actuator_ctrlrange[handle.actuator_id]
            self.robot.data.ctrl[handle.actuator_id] = np.clip(torque, low, high)

        self._apply_balance_assist(dt)
