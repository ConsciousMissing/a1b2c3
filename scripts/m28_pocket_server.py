import json
import math
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.active_workspace import ActiveInferenceWorkspace, NCCBridge, WorkspaceSignal
from core.multimodal_senses import MultimodalSensorium
from core.reality_engine import Pose2D, PredictiveSpatialTwin, SleepConsolidator

ncc = NCCBridge("core/libauren_ncc.so", hz=20.0)
ws = ActiveInferenceWorkspace(surprise_threshold=0.015)
twin = PredictiveSpatialTwin(geofence_radius_m=2.5, max_tilt_deg=35.0)
sleep_db = SleepConsolidator("~/.auren/persistent_self_model.db")
sensorium = MultimodalSensorium("~/.auren/persistent_self_model.db")

latest_state = {
    "winner": "quiet",
    "twin_status": "SAFE",
    "cycles": 0,
    "rules": 0,
    "senses": {},
}


def read_imu_once() -> tuple:
    if not shutil.which("termux-sensor"):
        return 0.0, 0.0, 0.0, 0.0
    try:
        out = subprocess.check_output(["termux-sensor", "-s", "accelerometer,gyroscope", "-n", "1"], timeout=2)
        data = json.loads(out.decode())
        acc, gyr = [0.0, 0.0, 9.81], [0.0, 0.0, 0.0]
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


def cognitive_worker():
    ncc.start()
    while True:
        latest_state["cycles"] += 1
        vx, omega, pitch, roll = read_imu_once()
        ncc.ingest(vx=vx, omega=omega, pitch=pitch, roll=roll, estop=False)
        st = ncc.snapshot()

        sense_signals, sense_info = sensorium.poll_all_signals(include_audio=(latest_state["cycles"] % 12 == 0))
        all_signals = [
            WorkspaceSignal("physical_imu", "Live IMU arousal", 0.15, st.arousal, precision=1.5),
            *sense_signals,
        ]
        win = ws.broadcast(all_signals)
        pose = Pose2D(st.x, st.y, st.theta, st.pitch_deg, st.roll_deg)
        _, reason, _ = twin.simulate_action(pose, st.vx, st.omega)

        if win:
            latest_state["winner"] = f"{win.source}: {win.content}"
            sleep_db.log_episode("multimodal_broadcast", latest_state["winner"], salience=min(1.0, st.arousal + 0.35))
        else:
            latest_state["winner"] = "quiet (monitoring reality)"

        latest_state["twin_status"] = reason
        latest_state["senses"] = sense_info

        if latest_state["cycles"] % 15 == 0 and st.arousal < 0.30:
            latest_state["rules"] += sleep_db.consolidate()
        time.sleep(0.35)


HTML_PAGE = """<!doctype html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Auren M28 Multimodal Reality</title>
<style>
body{background:#0b0e14;color:#e6edf3;font-family:monospace;padding:14px;margin:0}
.card{background:#151b26;border:1px solid #d4af37;border-radius:8px;padding:12px;margin-bottom:10px}
h2{color:#00e5ff;margin:0 0 10px 0;font-size:1.1em} .val{color:#ffd700}
#pad{width:100%;height:130px;background:#090d16;border:1px dashed #00e5ff;border-radius:8px;touch-action:none;display:flex;align-items:center;justify-content:center;color:#00e5ff}
button{background:#d4af37;color:#000;border:none;padding:9px 12px;border-radius:6px;font-weight:bold;margin:4px 4px 0 0}
input{background:#090d16;color:#fff;border:1px solid #d4af37;padding:8px;border-radius:6px;width:62%}
</style></head><body>
<h2>AUREN M28 // MULTIMODAL REALITY STREAM</h2>
<div class="card" id="telemetry">Initializing sensors...</div>
<div class="card">
  <div id="pad">TOUCH & DRAG HERE TO FEEL TACTILE INPUT</div>
</div>
<div class="card">
  <input id="vtxt" placeholder="Speak or type voice input..."/>
  <button onclick="sendVoice()">Send</button>
  <button onclick="listenMic()">Mic</button>
  <button onclick="pulse()">Surprise</button>
</div>
<script>
const pad = document.getElementById('pad');
pad.addEventListener('pointermove', e => {
  if(e.buttons === 0 && e.pointerType === 'mouse') return;
  const r = pad.getBoundingClientRect();
  const x = ((e.clientX - r.left)/r.width).toFixed(2);
  const y = ((e.clientY - r.top)/r.height).toFixed(2);
  pad.style.borderColor = '#ffd700';
  fetch(`/api/m28/touch?x=${x}&y=${y}&p=${(e.pressure||0.8).toFixed(2)}`);
});
async function sendVoice(){
  const t = document.getElementById('vtxt').value; if(!t) return;
  await fetch('/api/m28/voice?text=' + encodeURIComponent(t));
  document.getElementById('vtxt').value = '';
}
function listenMic(){
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if(!SR){ alert('Browser SpeechRecognition unavailable; type in box.'); return; }
  const rec = new SR();
  rec.onresult = e => {
    const txt = e.results[0][0].transcript;
    fetch('/api/m28/voice?text=' + encodeURIComponent(txt));
  };
  rec.start();
}
async function pulse(){ await fetch('/api/m28/ingest'); }
async function refresh(){
  const r = await fetch('/api/m28/state'); const d = await r.json();
  const s = d.senses || {};
  document.getElementById('telemetry').innerHTML =
    `Ticks: <span class="val">${d.tick_count}</span> | Arousal: <span class="val">${d.arousal.toFixed(3)}</span> | Color: <span style="background:${s.color||'#00e5ff'};padding:0 6px;color:#000">${s.color||'#00e5ff'}</span><br>`+
    `Pose: (${d.x.toFixed(2)}, ${d.y.toFixed(2)}) | Pitch: ${d.pitch_deg.toFixed(1)}° Roll: ${d.roll_deg.toFixed(1)}°<br>`+
    `Vision: ${s.vision||'n/a'}<br>Sound: ${s.sound||'n/a'} | Touch: ${s.touch||'n/a'}<br>`+
    `Voice: <span class="val">${s.voice||'none'}</span><br>`+
    `Workspace: <span class="val">${d.winner}</span><br>Twin: ${d.twin_status}`;
}
setInterval(refresh, 400); refresh();
</script></body></html>"""


class M28Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        if parsed.path == "/api/m28/touch":
            x = float(qs.get("x", [0.5])[0])
            y = float(qs.get("y", [0.5])[0])
            p = float(qs.get("p", [0.8])[0])
            sensorium.register_touch(x, y, p)
            ncc.ingest(0.25 * p, (x - 0.5) * 0.4, 1.0, 0.0, False)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
        elif parsed.path == "/api/m28/voice":
            txt = qs.get("text", [""])[0]
            sensorium.register_voice(txt, speak_ack=True)
            ncc.ingest(0.6, 0.0, 2.0, 0.0, False)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
        elif parsed.path == "/api/m28/ingest":
            ncc.ingest(1.1, 0.25, 4.0, 0.0, False)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
        elif parsed.path == "/api/m28/state":
            st = ncc.snapshot()
            payload = {
                "x": st.x, "y": st.y, "theta": st.theta,
                "pitch_deg": st.pitch_deg, "roll_deg": st.roll_deg,
                "arousal": st.arousal, "estop_active": st.estop_active,
                "tick_count": st.tick_count, **latest_state,
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode())
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode())


if __name__ == "__main__":
    threading.Thread(target=cognitive_worker, daemon=True).start()
    server = HTTPServer(("127.0.0.1", 8766), M28Handler)
    print("Multimodal Reality Stream live at http://127.0.0.1:8766 (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        ncc.stop()
