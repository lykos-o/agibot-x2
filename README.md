# intern SIM

A self-contained AGIBOT X2 Ultra simulation project for MuJoCo and ROS 2 Jazzy.
It includes the official robot model, a furnished lab world, joint-state access,
torque-limited control, assisted standing, a procedural walking demo, keyboard
control, a desktop dashboard, and a ROS 2 bridge.

## What is included

- Official X2 Ultra v1.3 model and meshes, vendored under its original license
- 31 actuated joints with position and velocity telemetry
- Standing pose and torque-limited PD controller
- Forward, lateral, and turning gait commands
- Optional virtual balance assist for reliable VM demonstrations
- Interactive MuJoCo world with steps, slalom markers, a target pad, and cameras
- Keyboard-driven 3D viewer
- Tkinter control dashboard
- ROS 2 `/cmd_vel`, joint trajectory, joint-state, and IMU integration
- Automated model and controller smoke tests

## Quick start

Ubuntu 24.04, ROS 2 Jazzy, Python 3.12, and MuJoCo are the tested environment.
From this folder:

```bash
./scripts/setup.sh
./scripts/test.sh
./scripts/run.sh --mode viewer
```

The runner enables CPU/software OpenGL by default because the development VM's
VMware graphics path flickers. On a machine with working GPU acceleration:

```bash
HOOMAN_SOFTWARE_RENDERING=0 ./scripts/run.sh --mode viewer
```

### Viewer controls

| Key | Action |
|---|---|
| `W` / `S` | Increase/decrease forward speed |
| `A` / `D` | Turn left/right |
| `X` | Stop and stand |
| `Space` | Toggle stand/walk |
| `R` | Reset the robot |
| `I` | Disable control (idle) |

Use the normal MuJoCo mouse controls to orbit, pan, and zoom.

## Other run modes

Headless standing smoke test:

```bash
./scripts/run.sh --mode headless --command stand --duration 5
```

Headless walking demo:

```bash
./scripts/run.sh --mode headless --command walk --forward 0.15 --yaw 0.1 --duration 5
```

Desktop dashboard:

```bash
./scripts/run.sh --mode gui
```

Disable the virtual balance aid for controller research:

```bash
./scripts/run.sh --mode headless --command stand --duration 5 --no-balance-assist
```

## ROS 2 bridge

Start the node:

```bash
./scripts/ros.sh
```

In another ROS-sourced terminal, drive it with:

```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.15}, angular: {z: 0.1}}"
```

Change mode or reset:

```bash
ros2 topic pub --once /hooman/mode std_msgs/msg/String "{data: stand}"
ros2 topic pub --once /hooman/mode std_msgs/msg/String "{data: reset}"
```

Topics:

| Direction | Topic | Type |
|---|---|---|
| Subscribe | `/cmd_vel` | `geometry_msgs/msg/Twist` |
| Subscribe | `/hooman/mode` | `std_msgs/msg/String` |
| Subscribe | `/joint_trajectory` | `trajectory_msgs/msg/JointTrajectory` |
| Publish | `/joint_states` | `sensor_msgs/msg/JointState` |
| Publish | `/imu/data` | `sensor_msgs/msg/Imu` |
| Publish | `/hooman/status` | `std_msgs/msg/String` |

The repository is also an `ament_python` package. After `colcon build
--symlink-install`, source `install/setup.bash` and run:

```bash
ros2 launch hooman_sim hooman_sim.launch.py
```

## Repository layout

```text
assets/worlds/             Custom MuJoCo environments
docs/                      Design notes
launch/                    ROS 2 launch file
scripts/                   Setup, run, ROS, and test entry points
src/hooman_sim/            Simulator, controller, GUI, and ROS bridge
tests/                     Automated smoke tests
third_party/agibot_x2_urdf Official X2 v1.3 model and upstream license
```

Generated folders (`.venv`, `build`, `install`, and `log`) stay inside this
project but are ignored by Git. Do not upload the virtual environment; GitHub
users can recreate it with `./scripts/setup.sh`.

## Scope and safety

The gait is an open-loop simulation demo assisted by kinematic base stabilization;
it is not AGIBOT's production walking controller and must not be deployed to
physical hardware. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

Project code is MIT licensed. The vendored robot assets use Mulan PSL v2; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
