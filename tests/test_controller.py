import math

from hooman_sim.controller import ControlMode


def test_standing_remains_finite(sim) -> None:
    sim.reset()
    sim.set_mode(ControlMode.STAND)
    state = sim.run_headless(1.0)
    assert sim.state_is_finite()
    assert abs(state.base_position[2] - 0.68) < 1e-6
    assert abs(state.base_rpy[0]) < 1e-6
    assert abs(state.base_rpy[1]) < 1e-6


def test_walk_command_generates_bounded_state(sim) -> None:
    sim.reset()
    sim.set_velocity(0.15, 0.0, 0.15)
    state = sim.run_headless(1.0)
    assert state.mode == "walk"
    assert sim.state_is_finite()
    assert 0.10 < state.base_position[0] < 0.20
    assert state.base_position[2] == 0.68
    assert all(math.isfinite(value) for value in state.joint_positions.values())
    for name, value in state.joint_positions.items():
        handle = sim.robot.joints[name]
        assert handle.lower - 1e-6 <= value <= handle.upper + 1e-6


def test_joint_target_is_clamped(sim) -> None:
    sim.reset()
    handle = sim.robot.joints["head_yaw_joint"]
    sim.set_joint_target("head_yaw_joint", 100.0)
    assert sim.controller.user_targets["head_yaw_joint"] == handle.upper
