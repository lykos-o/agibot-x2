from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration

from hooman_sim.paths import DEFAULT_WORLD, PROJECT_ROOT


def generate_launch_description() -> LaunchDescription:
    world = LaunchConfiguration("world")
    return LaunchDescription(
        [
            DeclareLaunchArgument("world", default_value=str(DEFAULT_WORLD)),
            ExecuteProcess(
                cmd=[
                    str(PROJECT_ROOT / ".venv" / "bin" / "python"),
                    "-m",
                    "hooman_sim.ros_bridge",
                    "--world",
                    world,
                ],
                output="screen",
            ),
        ]
    )

