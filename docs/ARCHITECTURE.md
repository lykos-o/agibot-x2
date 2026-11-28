# Architecture

```text
keyboard / connected GUI + viewer / ROS 2
          │
          ▼
  velocity + mode commands
          │
          ▼
 procedural gait generator ──► per-joint targets
          │
          ▼
 torque-limited PD controller + optional virtual balance assist
          │
          ▼
 MuJoCo X2 model ──► joint state, base pose, IMU, contacts
          │
          └────────► viewer / telemetry / ROS 2 topics
```

The upstream X2 model exposes 31 torque motors. `X2Controller` converts a standing
pose or periodic gait into joint targets, then computes bounded motor torques.
The optional balance aid kinematically fixes floating-base height, roll, and
pitch while integrating commanded planar velocity and yaw. This makes keyboard
demos reliable on a VM; disable it with
`--no-balance-assist` when developing a physically independent locomotion
controller.

The ROS bridge keeps MuJoCo in-process. It publishes joint and IMU state and
accepts velocity, mode, reset, and single-point joint trajectory commands.

The Tkinter dashboard and MuJoCo viewer also share one in-process simulation.
The viewer owns stepping while it is open; if it is closed, the dashboard keeps
the simulation running headlessly and can reopen the same viewer state.

