# intern SIM

A self-contained AGIBOT X2 Ultra simulation project for MuJoCo and ROS 2
Jazzy/Humble.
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

## Easiest launch (recommended)

This path is intended for someone who does not use the terminal:

1. Keep the complete downloaded repository in one folder.
2. Double-click **`Launch AGIBOT X2.sh`** and choose **Run** if Ubuntu asks.
3. On the first launch, wait while the local Python environment is prepared.
4. The control dashboard and connected 3D robot view open automatically.

Ubuntu may treat `.desktop` files as untrusted after a download. An additional
**`Launch AGIBOT X2.desktop`** launcher is included; right-click it and choose
**Allow Launching** once if that option is shown. The `.sh` launcher works
without installing anything outside the project folder.

The launcher shows a clear message when a system package is missing. The normal
Ubuntu Desktop prerequisites are:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-tk libgl1-mesa-dri
```

Setup details are written to `.logs/launcher.log` without cluttering the desktop.

## Supported Ubuntu versions

| Ubuntu | Python | Recommended ROS 2 | Support |
|---|---|---|---|
| 24.04 LTS | 3.12 | Jazzy | Tested |
| 22.04 LTS | 3.10 | Humble | Supported |

ROS 2 is optional for the viewer, GUI, keyboard control, and headless simulation.
The launch scripts automatically detect Jazzy or Humble and prefer the release
matching the host Ubuntu version. ROS topics and `ros2 launch` require ROS 2 to
be installed.

## Terminal quick start

From this folder:

```bash
./scripts/setup.sh --dev
./scripts/test.sh
./scripts/run.sh --mode gui
```

The GUI opens the MuJoCo 3D viewer automatically. It provides standing, walking,
idle, stopping, resetting, quick direction buttons, precise speed sliders, and a
balance-assist toggle. Closing the 3D window does not close the dashboard; use
**Open / reopen 3D view** to bring it back.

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

Dashboard without automatically opening the 3D window:

```bash
./scripts/run.sh --mode gui --no-viewer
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

On Ubuntu 24.04 this sources `/opt/ros/jazzy`; on Ubuntu 22.04 it sources
`/opt/ros/humble`. An already sourced `ROS_DISTRO` takes priority.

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

Generated folders (`.venv`, `.logs`, `build`, `install`, and `log`) stay inside this
project but are ignored by Git. Do not upload the virtual environment; GitHub
users can recreate it with `./scripts/setup.sh`.

## Scope and safety

The gait is an open-loop simulation demo assisted by kinematic base stabilization;
it is not AGIBOT's production walking controller and must not be deployed to
physical hardware. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

Project code is MIT licensed. The vendored robot assets use Mulan PSL v2; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
