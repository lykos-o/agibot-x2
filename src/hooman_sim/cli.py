from __future__ import annotations

import argparse
import json

from .controller import ControlMode
from .paths import DEFAULT_WORLD
from .simulation import HoomanSimulation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the AGIBOT X2 HOOMAN simulator")
    parser.add_argument("--mode", choices=("viewer", "headless", "gui", "ros"), default="viewer")
    parser.add_argument(
        "--command", choices=tuple(mode.value for mode in ControlMode), default="stand"
    )
    parser.add_argument(
        "--duration", type=float, default=5.0, help="Headless run duration in seconds"
    )
    parser.add_argument("--forward", type=float, default=0.0, help="Forward target speed in m/s")
    parser.add_argument("--lateral", type=float, default=0.0, help="Lateral target speed in m/s")
    parser.add_argument("--yaw", type=float, default=0.0, help="Yaw target rate in rad/s")
    parser.add_argument("--world", default=str(DEFAULT_WORLD))
    parser.add_argument("--no-viewer", action="store_true", help="GUI only: do not open 3D view")
    parser.add_argument(
        "--realtime", action="store_true", help="Pace headless simulation to wall time"
    )
    parser.add_argument("--no-balance-assist", action="store_true")
    return parser


def _telemetry_json(sim: HoomanSimulation) -> str:
    state = sim.telemetry()
    return json.dumps(
        {
            "sim_time": round(state.sim_time, 4),
            "mode": state.mode,
            "base_position": [round(value, 5) for value in state.base_position],
            "base_rpy": [round(value, 5) for value in state.base_rpy],
            "linear_velocity": [round(value, 5) for value in state.linear_velocity],
            "finite": sim.state_is_finite(),
        },
        indent=2,
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.mode == "gui":
        from .gui import main as gui_main

        gui_args = ["--world", args.world]
        if args.no_viewer:
            gui_args.append("--no-viewer")
        return gui_main(gui_args)
    if args.mode == "ros":
        from .ros_bridge import main as ros_main

        return ros_main(["--world", args.world])

    sim = HoomanSimulation(args.world, balance_assist=not args.no_balance_assist)
    sim.set_mode(args.command)
    if args.command == ControlMode.WALK.value:
        sim.set_velocity(args.forward or 0.15, args.lateral, args.yaw)

    if args.mode == "viewer":
        print("Controls: W/S forward, A/D turn, X stop, Space stand/walk, R reset, I idle")
        sim.run_viewer()
    else:
        sim.run_headless(args.duration, realtime=args.realtime)
        print(_telemetry_json(sim))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
