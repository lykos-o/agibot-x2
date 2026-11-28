from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

import mujoco
import numpy as np

from .controller import ControlMode, X2Controller, quaternion_to_euler
from .model import X2Model
from .paths import DEFAULT_WORLD


@dataclass(frozen=True)
class Telemetry:
    sim_time: float
    mode: str
    base_position: tuple[float, float, float]
    base_rpy: tuple[float, float, float]
    linear_velocity: tuple[float, float, float]
    joint_positions: dict[str, float]


class HoomanSimulation:
    def __init__(self, world_path=DEFAULT_WORLD, balance_assist: bool = True) -> None:
        self.robot = X2Model(world_path)
        self.controller = X2Controller(self.robot, balance_assist=balance_assist)
        self.controller.reset()
        self._lock = threading.RLock()
        self._stop = threading.Event()
        self._viewer = None

    @property
    def timestep(self) -> float:
        return float(self.robot.model.opt.timestep)

    @property
    def viewer_is_running(self) -> bool:
        return self._viewer is not None

    def reset(self) -> None:
        with self._lock:
            self.controller.reset()

    def set_mode(self, mode: ControlMode | str) -> None:
        with self._lock:
            self.controller.set_mode(mode)

    def set_velocity(self, forward: float, lateral: float, yaw: float) -> None:
        with self._lock:
            self.controller.set_velocity(forward, lateral, yaw)

    def set_joint_target(self, name: str, value: float) -> None:
        with self._lock:
            self.controller.set_joint_target(name, value)

    def set_balance_assist(self, enabled: bool) -> None:
        with self._lock:
            self.controller.balance_assist = enabled

    def step(self) -> None:
        with self._lock:
            self.controller.step(self.timestep)
            mujoco.mj_step(self.robot.model, self.robot.data)
            if self.controller.stabilize_base(self.timestep):
                mujoco.mj_forward(self.robot.model, self.robot.data)

    def telemetry(self) -> Telemetry:
        with self._lock:
            position, quat = self.robot.base_pose()
            linear, _ = self.robot.base_velocity()
            return Telemetry(
                sim_time=float(self.robot.data.time),
                mode=self.controller.mode.value,
                base_position=tuple(map(float, position)),
                base_rpy=tuple(map(float, quaternion_to_euler(quat))),
                linear_velocity=tuple(map(float, linear)),
                joint_positions=self.robot.joint_positions(),
            )

    def run_headless(
        self,
        duration: float,
        *,
        realtime: bool = False,
        on_step: Callable[[HoomanSimulation], None] | None = None,
    ) -> Telemetry:
        deadline = self.robot.data.time + duration
        while self.robot.data.time < deadline and not self._stop.is_set():
            started = time.perf_counter()
            self.step()
            if on_step:
                on_step(self)
            if realtime:
                remaining = self.timestep - (time.perf_counter() - started)
                if remaining > 0:
                    time.sleep(remaining)
        return self.telemetry()

    def _key_callback(self, keycode: int) -> None:
        key = chr(keycode).lower() if 0 <= keycode < 256 else ""
        velocity = self.controller.velocity
        if key == "w":
            self.set_velocity(velocity.forward + 0.05, velocity.lateral, velocity.yaw)
        elif key == "s":
            self.set_velocity(velocity.forward - 0.05, velocity.lateral, velocity.yaw)
        elif key == "a":
            self.set_velocity(velocity.forward, velocity.lateral, velocity.yaw + 0.12)
        elif key == "d":
            self.set_velocity(velocity.forward, velocity.lateral, velocity.yaw - 0.12)
        elif key == "x":
            self.set_velocity(0.0, 0.0, 0.0)
            self.set_mode(ControlMode.STAND)
        elif key == "r":
            self.reset()
        elif key == "i":
            self.set_mode(ControlMode.IDLE)
        elif key == " ":
            new_mode = (
                ControlMode.STAND if self.controller.mode is ControlMode.WALK else ControlMode.WALK
            )
            self.set_mode(new_mode)

    def run_viewer(self) -> None:
        import mujoco.viewer

        self._stop.clear()
        with mujoco.viewer.launch_passive(
            self.robot.model, self.robot.data, key_callback=self._key_callback
        ) as viewer:
            self._viewer = viewer
            while viewer.is_running() and not self._stop.is_set():
                started = time.perf_counter()
                self.step()
                viewer.sync()
                remaining = self.timestep - (time.perf_counter() - started)
                if remaining > 0:
                    time.sleep(remaining)
        self._viewer = None

    def stop(self) -> None:
        self._stop.set()

    def state_is_finite(self) -> bool:
        return bool(
            np.isfinite(self.robot.data.qpos).all()
            and np.isfinite(self.robot.data.qvel).all()
            and np.isfinite(self.robot.data.ctrl).all()
        )
