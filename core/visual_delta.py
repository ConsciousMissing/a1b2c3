import json
import shutil
import subprocess
from pathlib import Path
from typing import Optional, Tuple


class VisualDeltaObserver:
    def __init__(self, scratch_dir: str = "~/.auren/vision_cache"):
        self.cache_dir = Path(scratch_dir).expanduser()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.prev_digest: Optional[bytes] = None
        self.prev_size: int = 0
        self.prev_lux: Optional[float] = None
        self.prev_rssi: Optional[float] = None

    def _try_light_sensor(self) -> Optional[Tuple[float, str]]:
        if not shutil.which("termux-sensor"):
            return None
        try:
            out = subprocess.check_output(
                ["termux-sensor", "-a", "-n", "1"],
                timeout=2,
                stderr=subprocess.DEVNULL,
            )
            data = json.loads(out.decode())
            for k, v in data.items():
                vals = v.get("values", [])
                if ("light" in k.lower() or "lux" in k.lower() or "prox" in k.lower()) and vals:
                    lux = float(vals[0])
                    if self.prev_lux is None:
                        self.prev_lux = lux
                        return 0.05, f"AMBIENT_SENSOR_BASELINE ({k}: {lux:.1f})"
                    delta = min(1.0, abs(lux - self.prev_lux) / max(5.0, abs(self.prev_lux)))
                    self.prev_lux = lux
                    return delta, f"AMBIENT_SENSOR_DELTA={delta:.3f} ({lux:.1f})"
        except Exception:
            pass
        return None

    def _try_rf_and_interoception(self) -> Tuple[float, str]:
        # Tier 3: Live RF spatial signal (Wi-Fi RSSI) + kernel load interoception
        rssi = -60.0
        source = "KERNEL_INTEROCEPTION"
        if shutil.which("termux-wifi-connectioninfo"):
            try:
                out = subprocess.check_output(["termux-wifi-connectioninfo"], timeout=2, stderr=subprocess.DEVNULL)
                info = json.loads(out.decode())
                if "rssi" in info:
                    rssi = float(info["rssi"])
                    source = f"RF_SPATIAL_RSSI ({rssi:.0f} dBm)"
            except Exception:
                pass

        try:
            load_1m = float(Path("/proc/loadavg").read_text().split()[0])
        except Exception:
            load_1m = 0.5

        combined = abs(rssi) * 0.01 + load_1m * 0.1
        if self.prev_rssi is None:
            self.prev_rssi = combined
            return 0.05, f"ENV_BASELINE: {source} | load={load_1m:.2f}"

        delta = min(1.0, abs(combined - self.prev_rssi) * 2.5)
        self.prev_rssi = combined
        return delta, f"ENV_DELTA={delta:.3f} ({source} | load={load_1m:.2f})"

    def capture_and_score(self, camera_id: str = "0") -> Tuple[float, str]:
        # Tier 1: Camera frame delta
        if shutil.which("termux-camera-photo"):
            img_path = self.cache_dir / "latest_frame.jpg"
            try:
                subprocess.run(
                    ["termux-camera-photo", "-c", camera_id, str(img_path)],
                    timeout=3,
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                raw = img_path.read_bytes()
                if raw:
                    step = max(1, len(raw) // 64)
                    sample = raw[::step][:64]
                    if self.prev_digest is None:
                        self.prev_digest = sample
                        self.prev_size = len(raw)
                        return 0.05, "BASELINE_FRAME_CAPTURED"

                    min_len = min(len(sample), len(self.prev_digest))
                    byte_diff = sum(abs(sample[i] - self.prev_digest[i]) for i in range(min_len)) / (255.0 * max(1, min_len))
                    size_ratio = abs(len(raw) - self.prev_size) / max(1, self.prev_size)

                    self.prev_digest = sample
                    self.prev_size = len(raw)

                    surprise = min(1.0, (byte_diff * 1.8) + (size_ratio * 1.2))
                    return surprise, f"VISUAL_DELTA={surprise:.3f} (bytes={len(raw)})"
            except Exception:
                pass

        # Tier 2: Ambient light / proximity sensor
        lux_res = self._try_light_sensor()
        if lux_res is not None:
            return lux_res

        # Tier 3: Live RF spatial RSSI + kernel load interoception
        return self._try_rf_and_interoception()


if __name__ == "__main__":
    obs = VisualDeltaObserver()
    score, status = obs.capture_and_score()
    print(f"Visual Observer -> Score: {score:.3f} | Status: {status}")
