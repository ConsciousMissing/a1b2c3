import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.active_workspace import ActiveInferenceWorkspace, NCCBridge, WorkspaceSignal
from core.reality_engine import Pose2D, PredictiveSpatialTwin, SleepConsolidator


def main():
    ncc = NCCBridge("core/libauren_ncc.so", hz=20.0)
    ws = ActiveInferenceWorkspace(surprise_threshold=0.015)
    twin = PredictiveSpatialTwin(geofence_radius_m=2.5)
    sleep = SleepConsolidator("~/.auren/persistent_self_model.db")

    ncc.start()
    print("Auren M28 Continuous Loop active on Termux (Ctrl+C to stop)...")

    try:
        cycle = 0
        while True:
            cycle += 1
            vx = 0.8 if cycle % 4 == 0 else 0.0
            ncc.ingest(vx=vx, omega=0.05, pitch=1.2, roll=-0.4, estop=False)
            state = ncc.snapshot()

            winner = ws.broadcast([
                WorkspaceSignal("ncc_arousal", "Sensorimotor state delta", 0.2, state.arousal, precision=1.5),
                WorkspaceSignal("self_check", "Periodic integrity heartbeat", 0.1, 0.105, precision=0.9),
            ])

            if winner:
                pose = Pose2D(state.x, state.y, state.theta, state.pitch_deg, state.roll_deg)
                safe, reason, _ = twin.simulate_action(pose, linear_v=state.vx, angular_w=state.omega)
                note = f"Cycle {cycle} | Broadcast={winner.source} | Arousal={state.arousal:.2f} | Twin={reason}"
                print(note)
                sleep.log_episode("m28_cycle", note, salience=min(1.0, state.arousal + 0.3))

            if cycle % 8 == 0 and state.arousal < 0.35:
                promoted = sleep.consolidate()
                if promoted:
                    print(f"[Sleep Consolidation] Promoted {promoted} rules to semantic memory.")

            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping M28 loop cleanly...")
    finally:
        ncc.stop()


if __name__ == "__main__":
    main()
