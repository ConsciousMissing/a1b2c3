import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.active_workspace import ActiveInferenceWorkspace, NCCBridge, WorkspaceSignal
from core.reality_engine import Pose2D, PredictiveSpatialTwin, SleepConsolidator


def read_battery() -> dict:
    if not shutil.which("termux-battery-status"):
        return {"percentage": 80, "status": "UNPLUGGED", "temperature": 30.0}
    try:
        out = subprocess.check_output(["termux-battery-status"], timeout=2)
        return json.loads(out.decode())
    except Exception:
        return {"percentage": 80, "status": "UNKNOWN", "temperature": 30.0}


def read_imu_once() -> tuple:
    # Returns (linear_accel_mag, angular_z, pitch_deg, roll_deg)
    if not shutil.which("termux-sensor"):
        return 0.0, 0.0, 0.0, 0.0
    try:
        out = subprocess.check_output(
            ["termux-sensor", "-s", "accelerometer,gyroscope", "-n", "1"],
            timeout=3,
        )
        data = json.loads(out.decode())
        acc = [0.0, 0.0, 9.81]
        gyr = [0.0, 0.0, 0.0]
        for k, v in data.items():
            vals = v.get("values", [])
            if "accel" in k.lower() and len(vals) >= 3:
                acc = vals[:3]
            elif "gyro" in k.lower() and len(vals) >= 3:
                gyr = vals[:3]
        ax, ay, az = acc
        pitch = math.degrees(math.atan2(ax, math.hypot(ay, az)))
        roll = math.degrees(math.atan2(ay, math.hypot(ax, az)))
        dyn_accel = abs(math.hypot(ax, ay, az) - 9.81)
        return dyn_accel, gyr[2], pitch, roll
    except Exception:
        return 0.0, 0.0, 0.0, 0.0


def main():
    has_api = bool(shutil.which("termux-sensor"))
    print(f"Termux:API Hardware Sensors: {'ACTIVE' if has_api else 'FALLBACK (install termux-api pkg + app for live IMU)'}")

    ncc = NCCBridge("core/libauren_ncc.so", hz=20.0)
    ws = ActiveInferenceWorkspace(surprise_threshold=0.02)
    twin = PredictiveSpatialTwin(geofence_radius_m=2.5, max_tilt_deg=35.0)
    sleep = SleepConsolidator("~/.auren/persistent_self_model.db")

    ncc.start()
    try:
        cycle = 0
        while True:
            cycle += 1
            vx, omega, pitch, roll = read_imu_once()
            batt = read_battery()
            charging = batt.get("status") in ("CHARGING", "FULL")

            ncc.ingest(vx=vx, omega=omega, pitch=pitch, roll=roll, estop=False)
            state = ncc.snapshot()

            winner = ws.broadcast([
                WorkspaceSignal("physical_imu", "Real-world device motion/tilt", 0.15, state.arousal, precision=1.6),
                WorkspaceSignal("interoception", f"Battery {batt.get('percentage')}%", 0.2, 1.0 - (batt.get("percentage", 80) / 100.0), precision=1.0),
            ])

            if winner:
                pose = Pose2D(state.x, state.y, state.theta, state.pitch_deg, state.roll_deg)
                safe, reason, _ = twin.simulate_action(pose, linear_v=state.vx, angular_w=state.omega)
                msg = (
                    f"[Real-Time] Cycle {cycle} | Winner={winner.source} | "
                    f"Pitch={state.pitch_deg:.1f}° Roll={state.roll_deg:.1f}° | "
                    f"Arousal={state.arousal:.2f} | {reason}"
                )
                print(msg)
                sleep.log_episode("hardware_reality", msg, salience=min(1.0, state.arousal + 0.25))

            if charging and state.arousal < 0.30 and cycle % 5 == 0:
                promoted = sleep.consolidate()
                if promoted:
                    print(f"[AC Sleep Consolidation] Promoted {promoted} rules while charging.")

            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping hardware reality bridge...")
    finally:
        ncc.stop()


if __name__ == "__main__":
    main()
