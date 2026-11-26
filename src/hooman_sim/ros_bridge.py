from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

from .controller import ControlMode
from .paths import DEFAULT_WORLD
from .simulation import HoomanSimulation


@dataclass
class RosTypes:
    rclpy: object
    Node: type
    Twist: type
    Imu: type
    JointState: type
    String: type
    JointTrajectory: type


def _load_ros() -> RosTypes:
    try:
        import rclpy
        from geometry_msgs.msg import Twist
        from rclpy.node import Node
        from sensor_msgs.msg import Imu, JointState
        from std_msgs.msg import String
        from trajectory_msgs.msg import JointTrajectory
    except ImportError as exc:
        raise RuntimeError(
            "ROS 2 Python packages are unavailable. Run through scripts/ros.sh or "
            "source /opt/ros/jazzy/setup.bash first."
        ) from exc
    return RosTypes(rclpy, Node, Twist, Imu, JointState, String, JointTrajectory)


def _make_node(types: RosTypes, world: str, viewer: bool):
    class HoomanRosNode(types.Node):
        def __init__(self) -> None:
            super().__init__("hooman_sim")
            self.sim = HoomanSimulation(world)
            self.joint_pub = self.create_publisher(types.JointState, "/joint_states", 10)
            self.imu_pub = self.create_publisher(types.Imu, "/imu/data", 10)
            self.mode_pub = self.create_publisher(types.String, "/hooman/status", 10)
            self.create_subscription(types.Twist, "/cmd_vel", self._on_velocity, 10)
            self.create_subscription(types.String, "/hooman/mode", self._on_mode, 10)
            self.create_subscription(
                types.JointTrajectory, "/joint_trajectory", self._on_trajectory, 10
            )
            self.steps_per_tick = max(1, round(0.005 / self.sim.timestep))
            self.publish_divisor = 4
            self.tick_count = 0
            self.timer = self.create_timer(0.005, self._tick)
            self.get_logger().info(
                "HOOMAN SIM ready: publish /cmd_vel or /hooman/mode (stand, walk, idle, reset)"
            )
            if viewer:
                self.get_logger().warning(
                    "The ROS bridge is headless. Run a viewer separately only for visual inspection."
                )

        def _on_velocity(self, message) -> None:
            self.sim.set_velocity(message.linear.x, message.linear.y, message.angular.z)

        def _on_mode(self, message) -> None:
            value = message.data.strip().lower()
            if value == "reset":
                self.sim.reset()
                return
            try:
                self.sim.set_mode(ControlMode(value))
            except ValueError:
                self.get_logger().warning(f"Unknown mode: {value!r}")

        def _on_trajectory(self, message) -> None:
            if not message.points:
                return
            point = message.points[0]
            for name, position in zip(message.joint_names, point.positions):
                if name not in self.sim.robot.joints:
                    self.get_logger().warning(f"Ignoring unknown joint: {name}")
                    continue
                self.sim.set_joint_target(name, position)
            self.sim.set_mode(ControlMode.STAND)

        def _tick(self) -> None:
            for _ in range(self.steps_per_tick):
                self.sim.step()
            self.tick_count += 1
            if self.tick_count % self.publish_divisor == 0:
                self._publish_state()

        def _publish_state(self) -> None:
            now = self.get_clock().now().to_msg()
            state = self.sim.telemetry()

            joint = types.JointState()
            joint.header.stamp = now
            joint.name = list(self.sim.robot.joint_names)
            joint.position = [state.joint_positions[name] for name in joint.name]
            velocities = self.sim.robot.joint_velocities()
            joint.velocity = [velocities[name] for name in joint.name]
            self.joint_pub.publish(joint)

            imu = types.Imu()
            imu.header.stamp = now
            imu.header.frame_id = "pelvis"
            _, quat = self.sim.robot.base_pose()
            _, angular = self.sim.robot.base_velocity()
            imu.orientation.w = float(quat[0])
            imu.orientation.x = float(quat[1])
            imu.orientation.y = float(quat[2])
            imu.orientation.z = float(quat[3])
            imu.angular_velocity.x = float(angular[0])
            imu.angular_velocity.y = float(angular[1])
            imu.angular_velocity.z = float(angular[2])
            self.imu_pub.publish(imu)

            status = types.String()
            status.data = state.mode
            self.mode_pub.publish(status)

    return HoomanRosNode()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ROS 2 bridge for HOOMAN SIM")
    parser.add_argument("--world", default=str(DEFAULT_WORLD))
    parser.add_argument("--viewer", action="store_true")
    args, ros_args = parser.parse_known_args(argv)

    try:
        types = _load_ros()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    types.rclpy.init(args=ros_args)
    world = args.world or str(DEFAULT_WORLD)
    node = _make_node(types, world, args.viewer)
    try:
        types.rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.sim.stop()
        node.destroy_node()
        if types.rclpy.ok():
            types.rclpy.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
