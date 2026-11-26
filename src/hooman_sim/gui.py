from __future__ import annotations

import argparse
import threading
import time

from .controller import ControlMode
from .paths import DEFAULT_WORLD
from .simulation import HoomanSimulation


class ControlDashboard:
    def __init__(self, root, sim: HoomanSimulation) -> None:
        import tkinter as tk
        from tkinter import ttk

        self.tk = tk
        self.root = root
        self.sim = sim
        self.worker: threading.Thread | None = None
        self.running = threading.Event()

        root.title("HOOMAN SIM — AGIBOT X2 Control")
        root.geometry("760x580")
        root.minsize(680, 500)

        style = ttk.Style()
        style.configure("Title.TLabel", font=("Sans", 18, "bold"))
        style.configure("Value.TLabel", font=("Monospace", 10))

        outer = ttk.Frame(root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="HOOMAN SIM", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="AGIBOT X2 • MuJoCo control dashboard").pack(anchor="w", pady=(0, 16))

        controls = ttk.LabelFrame(outer, text="Robot control", padding=12)
        controls.pack(fill="x")
        button_row = ttk.Frame(controls)
        button_row.pack(fill="x")
        ttk.Button(
            button_row, text="Stand", command=lambda: self.sim.set_mode(ControlMode.STAND)
        ).pack(side="left", padx=4)
        ttk.Button(
            button_row, text="Walk", command=lambda: self.sim.set_mode(ControlMode.WALK)
        ).pack(side="left", padx=4)
        ttk.Button(
            button_row, text="Idle", command=lambda: self.sim.set_mode(ControlMode.IDLE)
        ).pack(side="left", padx=4)
        ttk.Button(button_row, text="Stop motion", command=self._stop_motion).pack(
            side="left", padx=4
        )
        ttk.Button(button_row, text="Reset", command=self.sim.reset).pack(side="left", padx=4)

        self.forward = tk.DoubleVar(value=0.0)
        self.lateral = tk.DoubleVar(value=0.0)
        self.yaw = tk.DoubleVar(value=0.0)
        self._add_slider(controls, "Forward speed", self.forward, -0.35, 0.35)
        self._add_slider(controls, "Lateral speed", self.lateral, -0.18, 0.18)
        self._add_slider(controls, "Yaw rate", self.yaw, -0.8, 0.8)
        ttk.Button(controls, text="Apply velocity", command=self._apply_velocity).pack(
            anchor="e", pady=(8, 0)
        )

        status = ttk.LabelFrame(outer, text="Live telemetry", padding=12)
        status.pack(fill="both", expand=True, pady=(14, 0))
        self.status_text = tk.StringVar(value="Starting simulation…")
        ttk.Label(status, textvariable=self.status_text, style="Value.TLabel", justify="left").pack(
            anchor="nw"
        )

        ttk.Label(
            outer,
            text="For the interactive 3D view run:  ./scripts/run.sh --mode viewer",
        ).pack(anchor="w", pady=(12, 0))

        root.protocol("WM_DELETE_WINDOW", self.close)
        self.start()
        self._refresh()

    def _add_slider(self, parent, label, variable, lower, upper) -> None:
        from tkinter import ttk

        row = ttk.Frame(parent)
        row.pack(fill="x", pady=(10, 0))
        ttk.Label(row, text=label, width=18).pack(side="left")
        ttk.Scale(row, variable=variable, from_=lower, to=upper).pack(
            side="left", fill="x", expand=True
        )
        ttk.Label(row, textvariable=variable, width=8).pack(side="left", padx=(8, 0))

    def _apply_velocity(self) -> None:
        self.sim.set_velocity(self.forward.get(), self.lateral.get(), self.yaw.get())

    def _stop_motion(self) -> None:
        self.forward.set(0.0)
        self.lateral.set(0.0)
        self.yaw.set(0.0)
        self.sim.set_velocity(0.0, 0.0, 0.0)
        self.sim.set_mode(ControlMode.STAND)

    def start(self) -> None:
        self.running.set()
        self.worker = threading.Thread(target=self._simulation_loop, daemon=True)
        self.worker.start()

    def _simulation_loop(self) -> None:
        while self.running.is_set():
            started = time.perf_counter()
            self.sim.step()
            remaining = self.sim.timestep - (time.perf_counter() - started)
            if remaining > 0:
                time.sleep(remaining)

    def _refresh(self) -> None:
        state = self.sim.telemetry()
        x, y, z = state.base_position
        roll, pitch, yaw = state.base_rpy
        vx, vy, vz = state.linear_velocity
        self.status_text.set(
            f"mode             {state.mode}\n"
            f"simulation time  {state.sim_time:8.2f} s\n"
            f"base position    x={x:+.3f}  y={y:+.3f}  z={z:+.3f} m\n"
            f"orientation      roll={roll:+.3f}  pitch={pitch:+.3f}  yaw={yaw:+.3f} rad\n"
            f"linear velocity  vx={vx:+.3f}  vy={vy:+.3f}  vz={vz:+.3f} m/s\n"
            f"actuated joints  {len(state.joint_positions)}\n"
            f"state finite     {self.sim.state_is_finite()}"
        )
        if self.running.is_set():
            self.root.after(100, self._refresh)

    def close(self) -> None:
        self.running.clear()
        self.sim.stop()
        if self.worker:
            self.worker.join(timeout=1.0)
        self.root.destroy()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HOOMAN SIM control dashboard")
    parser.add_argument("--world", default=str(DEFAULT_WORLD))
    args = parser.parse_args(argv)

    try:
        import tkinter as tk
    except ImportError as exc:
        raise SystemExit(
            "Tkinter is required. Install it with: sudo apt install python3-tk"
        ) from exc

    sim = HoomanSimulation(args.world)
    root = tk.Tk()
    ControlDashboard(root, sim)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
