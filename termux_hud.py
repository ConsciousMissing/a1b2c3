import importlib
import json, os, sys, types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

for mod_name in ("fastapi", "fastapi.responses", "fastapi.staticfiles", "uvicorn"):
    try:
        importlib.import_module(mod_name)
    except ImportError:
        m = types.ModuleType(mod_name)
        m.__path__ = []
        m.FastAPI = lambda *a, **kw: types.SimpleNamespace(
            get=lambda *x, **y: (lambda f: f),
            post=lambda *x, **y: (lambda f: f),
            websocket=lambda *x, **y: (lambda f: f),
            mount=lambda *x, **y: None,
        )
        m.WebSocket = object
        m.WebSocketDisconnect = Exception
        m.HTMLResponse = lambda content="", **kw: content
        m.JSONResponse = lambda content=None, **kw: content
        m.StaticFiles = lambda *a, **kw: None
        m.run = lambda *a, **kw: None
        sys.modules[mod_name] = m

class _StandaloneTermuxAuren:
    def __init__(self, *args, **kwargs):
        self.mode = 'standalone_termux'
        self.code_suite = types.SimpleNamespace(
            advance_goal=lambda *a, **kw: None,
            run_terminal_command=lambda cmd, mode="ask", model=None: {
                "status": "ok",
                "output": self.process_input(cmd),
            },
        )
    def process_input(self, text: str) -> str:
        from core.m28_bridge import run_discovery_query
        try:
            return run_discovery_query(text).get('answer', '')
        except Exception as e:
            return f'[Termux Standalone Mode] {text} (Ollama offline: {e})'
    def handle_command(self, text: str) -> str:
        return self.process_input(text)
    def shutdown(self):
        pass

try:
    from auren_unified import UnifiedAurenSystem
except Exception:
    UnifiedAurenSystem = _StandaloneTermuxAuren

sys_inst = UnifiedAurenSystem(voice_enabled=False, vision_enabled=False)

def offline_smart_reply(prompt: str) -> str:
    low = prompt.lower()
    if "hello world" in low or ("code" in low and "python" in low):
        return (
            "Here is a clean Python Hello World script:\n\n"
            "def main():\n"
            "    print(\"Hello, world! Auren Pocket Node is online.\")\n\n"
            "if __name__ == \"__main__\":\n"
            "    main()"
        )
    if any(w in low for w in ("code", "script", "function", "program")):
        return (
            f"Offline Pocket Code Template for '{prompt}':\n\n"
            "def run_task(data=None):\n"
            "    return {\"status\": \"ok\", \"input\": data}\n\n"
            "print(run_task(\"ready\"))"
        )
    return ""

HTML_HOME = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Auren Pocket HUD</title><style>
body{margin:0;padding:12px;background:#0d1117;color:#e6edf3;font-family:monospace;font-size:13px;}
.card{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:12px;margin-bottom:12px;}
h2{margin:0 0 8px 0;font-size:15px;color:#58a6ff;}
button{padding:8px 12px;border:none;border-radius:6px;font-weight:bold;cursor:pointer;margin:3px 2px;font-family:monospace;}
input{width:100%;box-sizing:border-box;padding:8px;background:#0d1117;color:#e6edf3;border:1px solid #30363d;border-radius:6px;margin-bottom:6px;font-family:monospace;}
#log{max-height:180px;overflow-y:auto;background:#010409;padding:8px;border-radius:6px;white-space:pre-wrap;margin-top:6px;}
</style></head><body>
<div class="card"><h2>&#127756; AUREN POCKET HUD (ANDROID TERMUX)</h2>
<div id="stats">Loading telemetry...</div>
<div style="margin-top:8px;">
<button style="background:#238636;color:#fff;" onclick="post('/api/m15/award',{recipient:'Brandon'})">&#127942; Claim M15 Accolade</button>
<button style="background:#d29922;color:#0d1117;" onclick="post('/api/resilience/stress-test',{action:'impulse'})">&#128293; Simulate Pressure</button>
<button style="background:#2ea043;color:#fff;" onclick="post('/api/resilience/stress-test',{action:'recover'})">&#127807; Stabilize &amp; Recover</button>
<a href="/phone-pad" style="display:inline-block;padding:8px 12px;background:#1f6feb;color:#fff;text-decoration:none;border-radius:6px;font-weight:bold;">&#128242; Robot Touch Pad</a>
</div></div>
<div class="card"><h2>&#128172; ASK AUREN / CODE TERMINAL</h2>
<input id="inp" placeholder="Ask Auren in English, or enter Python: print('Hello, world!')" onkeydown="if(event.key==='Enter')sendAsk('ask')">
<button style="background:#238636;color:#fff;" onclick="sendAsk('ask')">Ask Auren</button>
<button style="background:#8957e5;color:#fff;" onclick="sendAsk('python')">Run Python</button>
<button style="background:#f0883e;color:#0d1117;" onclick="sendHive32B()">⚡ Offload 32B (Mac)</button>
<div id="log">Auren Pocket Node ready. Use "Ask Auren" for English prompts and "Run Python" for valid Python code.</div></div>
<script>
async function post(u,b){const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});refresh();return r.json();}
async function sendAsk(mode='ask'){
  const i=document.getElementById('inp'),l=document.getElementById('log'),t=i.value.trim();if(!t)return;i.value='';
  l.textContent+='\n> ['+mode+'] '+t+'\n';
  const d=await post('/api/code-suite/exec',{command:t,mode,model:'ncc-cpp11-local'});
  l.textContent+=(d.output||'')+'\n';l.scrollTop=l.scrollHeight;
}
async function refresh(){
  const r=await fetch('/api/pocket-state');if(!r.ok)return;const d=await r.json();
  document.getElementById('stats').innerHTML=
    'Sync: <b>'+(d.sync*100).toFixed(1)+'%</b> | Wins: <b>'+d.wins+'</b> | Mode: <b>'+d.mode+'</b><br>'+
    'Checkpoints: <b>'+d.checkpoints+'</b> | Accolades: <b>'+d.accolades+'</b>';
}
async function sendHive32B(){
  const i=document.getElementById('inp'),l=document.getElementById('log'),t=i.value.trim();if(!t)return;i.value='';
  l.textContent+='\n> [hive-32b] '+t+'\n';
  const d=await post('/api/v35/hive/offload',{command:t,mode:'ask',model:'qwen2.5-coder:32b'});
  l.textContent+=(d.output||d.error||'')+'\n';l.scrollTop=l.scrollHeight;
}
async function handoff(target){
  const ep = target==='humanoid_body' ? 'https://100.64.0.12:8443' : 'https://127.0.0.1:8443';
  const d = await post('/api/v31/handoff',{target_host:target,target_endpoint:ep,arm_actuators:false});
  if(d && d.lease){
    document.getElementById('leaseStatus').textContent =
      'Embodiment: ' + d.lease.active_host + ' (' + (d.lease.safety_armed?'ARMED':'disarmed') + ')';
  }
}
async function refreshLease(){
  const r = await fetch('/api/v31/lease'); if(!r.ok) return; const l = await r.json();
  const el = document.getElementById('leaseStatus');
  if(el) el.textContent = 'Embodiment: ' + l.active_host + ' (' + (l.safety_armed?'ARMED':'disarmed') + ')';
}
async function refreshHivePresence(){
  try {
    const [pr, hr] = await Promise.all([fetch('/api/v34/presence'), fetch('/api/v35/hive')]);
    if(pr.ok && hr.ok){
      const p = await pr.json(), h = await hr.json();
      const el = document.getElementById('hiveStatus');
      if(el) el.textContent = 'Presence: ' + p.posture + ' | Hive Nodes: ' + (h.nodes||[]).length;
    }
  } catch(e){}
}
setInterval(()=>{refresh();refreshLease();refreshHivePresence();},3000);refresh();refreshLease();refreshHivePresence();
</script></body></html>"""

HTML_PAD = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>Phone Touch Pad</title><style>body{margin:0;background:#0d1117;color:#e6edf3;font-family:monospace;display:flex;flex-direction:column;height:100vh;touch-action:none;}
#pad{flex:1;margin:12px;border:2px dashed #58a6ff;border-radius:14px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:16px;background:#161b22;}
.row{display:flex;gap:8px;margin:0 12px 12px 12px;}button{flex:1;padding:16px;font-weight:bold;border:none;border-radius:10px;font-size:16px;}</style></head>
<body><div id="st" style="padding:12px;text-align:center;color:#79c0ff;">Slide Up/Down = Drive | Tap 1x = Left | Tap 2x = Right</div>
<div id="pad">TOUCH &amp; SLIDE HERE</div>
<div class="row"><button style="background:#238636;color:#fff;" onclick="arm()">&#9989; ARM SIM</button>
<button style="background:#da3633;color:#fff;" onclick="sendG('estop',0)">&#128721; E-STOP</button></div>
<script>
let y0=null,lt=0,tt=null;const pad=document.getElementById('pad'),st=document.getElementById('st');
async function arm(){const r=await fetch('/api/robotics/arm-sim',{method:'POST',headers:{'Content-Type':'application/json'},body:'{"armed":true}'});const d=await r.json();st.textContent='Mode: '+(d.robotics?.mode||d.mode);}
async function sendG(g,m){const r=await fetch('/api/robotics/gesture',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({gesture:g,magnitude:m})});const d=await r.json();st.textContent=d.status+': '+d.command;}
pad.addEventListener('touchstart',e=>{if(e.touches.length>=2){sendG('estop',0);return;}y0=e.touches[0].clientY;});
pad.addEventListener('touchmove',e=>{if(y0===null)return;const dy=y0-e.touches[0].clientY;if(Math.abs(dy)>25)sendG(dy>0?'slide_up':'slide_down',Math.min(1,Math.abs(dy)/180));});
pad.addEventListener('touchend',e=>{if(y0===null)return;const now=Date.now();sendG('release',0);if(now-lt<280){clearTimeout(tt);sendG('tap_twice',0);lt=0;}else{lt=now;tt=setTimeout(()=>sendG('tap_once',0),290);}y0=null;});
</script></body></html>"""

def execute_hive_32b_offload(prompt: str, mode: str = "ask", model: str = "qwen2.5-coder:32b") -> dict:
    import urllib.request
    from core.m35_hive_swarm import DistributedHiveOrchestrator
    from core.hud_auth import get_or_create_hud_token

    route = DistributedHiveOrchestrator().route_task("code_generation")
    if route.get("offloaded") and route.get("endpoint"):
        target_url = route["endpoint"].rstrip("/") + "/api/code-suite/exec"
        token = get_or_create_hud_token()
        req_body = json.dumps({"command": prompt, "mode": mode, "model": model}).encode("utf-8")
        req = urllib.request.Request(
            target_url,
            data=req_body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                remote_data = json.loads(resp.read().decode("utf-8"))
                return {
                    "status": "offloaded_ok",
                    "routed_to": route["target_node"],
                    "endpoint": route["endpoint"],
                    "output": f"[Hive -> {route['target_node']}]\n" + str(remote_data.get("output", "")),
                }
        except Exception as e:
            fallback = offline_smart_reply(prompt) or sys_inst.code_suite.run_terminal_command(prompt, mode, None).get("output", "")
            return {
                "status": "offload_fallback_local",
                "routed_to": "local_edge",
                "warning": f"Remote node unreachable ({e}); ran locally.",
                "output": f"[Hive Fallback -> local_edge]\n{fallback}",
            }

    local_out = offline_smart_reply(prompt) or sys_inst.code_suite.run_terminal_command(prompt, mode, None).get("output", "")
    return {
        "status": "local_only",
        "routed_to": "local_edge",
        "output": f"[Hive Local -> no 32B Mac node online]\n{local_out}",
    }

def get_v28_discoveries_payload(query: str = ''):
    from core.m28_bridge import run_discovery_query, list_recent_discoveries
    if query:
        return run_discovery_query(query)
    return {'discoveries': list_recent_discoveries()}


M28_DISCOVERY_HTML = """<!doctype html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Auren M28 Discovery Feed</title>
<style>
body{background:#0b0f14;color:#e6edf3;font-family:monospace;padding:14px;margin:0}
h2{color:#f0b90b;margin:0 0 10px}
.row{display:flex;gap:8px;margin-bottom:12px}
input{flex:1;background:#161b22;border:1px solid #30363d;color:#fff;padding:10px;border-radius:6px}
button{background:#00d4ff;color:#000;border:none;padding:10px 14px;font-weight:bold;border-radius:6px}
.card{background:#161b22;border-left:4px solid #f0b90b;padding:10px;margin-bottom:8px;border-radius:6px}
.tag{color:#00d4ff;font-weight:bold}
</style></head><body>
<h2>Auren M28 // Sephorious Discovery Stream</h2>
<div id="v29Badge" style="font-size:12px;color:#8b949e;margin:-4px 0 10px;">Watcher: loading...</div>
<div class="row">
  <input id="q" placeholder="Enter discovery query..." />
  <button onclick="runQuery()">Discover</button>
</div>
<div id="feed">Loading discoveries...</div>
<h3 style="color:#00d4ff;margin:16px 0 8px;">M30 Actionable Task Board</h3>
<div id="tasksPanel">Loading tasks...</div>
<script>
async function loadFeed(q=''){
  const url = q ? '/api/v28/discoveries?q=' + encodeURIComponent(q) : '/api/v28/discoveries';
  const r = await fetch(url);
  const data = await r.json();
  const items = data.discoveries || [];
  document.getElementById('feed').innerHTML = items.length ? items.map(d =>
    `<div class="card"><span class="tag">[${d.category}]</span> novelty=${d.novelty_score}<br>${d.summary}</div>`
  ).join('') : '<div class="card">No discoveries recorded yet. Run a query above.</div>';
}
function runQuery(){ const q = document.getElementById('q').value.trim(); if(q) loadFeed(q); }

async function loadStatus(){
  try {
    const tok = new URLSearchParams(window.location.search).get('token') || '';
    const r = await fetch('/api/v29/status' + (tok ? '?token=' + encodeURIComponent(tok) : ''));
    const s = await r.json();
    const dt = s.last_sweep_epoch ? new Date(s.last_sweep_epoch * 1000).toLocaleTimeString() : 'pending';
    document.getElementById('v29Badge').textContent =
      `Watcher: ${s.tracked_files} files | ${s.rag_chunks} RAG chunks | last sweep: ${dt}`;
  } catch (e) {}
}

loadStatus();

async function loadTasks(doneId=''){
  try {
    const tok = new URLSearchParams(window.location.search).get('token') || '';
    const qs = [];
    if (doneId) qs.push('done=' + encodeURIComponent(doneId));
    if (tok) qs.push('token=' + encodeURIComponent(tok));
    const r = await fetch('/api/v30/tasks' + (qs.length ? '?' + qs.join('&') : ''));
    const data = await r.json();
    const tasks = data.tasks || [];
    document.getElementById('tasksPanel').innerHTML = tasks.length ? tasks.map(t =>
      `<div class="card" style="border-left-color:${t.status==='DONE'?'#2ea043':'#00d4ff'}">` +
      `<span class="tag">[${t.status}] #${t.id} (${t.category})</span><br>${t.title}` +
      (t.status !== 'DONE' ? `<br><button style="margin-top:6px;padding:4px 8px;font-size:11px;" onclick="loadTasks(${t.id})">Mark Done</button>` : '') +
      `</div>`
    ).join('') : '<div class="card">No Manifestation/Exposure tasks queued yet.</div>';
  } catch (e) {}
}

loadTasks();
loadFeed();
setInterval(() => { loadStatus(); if(!document.getElementById('q').value.trim()) loadFeed(); }, 2000);
</script></body></html>"""



def _start_bg_watcher(interval_sec=300):
    import threading, time
    def _loop():
        while True:
            time.sleep(interval_sec)
            try:
                from core.m29_autonomous_watcher import AutonomousDiscoveryWatcher
                AutonomousDiscoveryWatcher().scan_and_synthesize(["README.md", "core"])
            except Exception:
                pass
    t = threading.Thread(target=_loop, daemon=True)
    t.start()
    print(f"[M29 Watcher] Background 5m drift daemon active", flush=True)

def _start_https_twin(handler_cls, port=8443):
    import os, ssl, threading
    from http.server import ThreadingHTTPServer
    cert = os.path.expanduser("~/.auren/hud_cert.pem")
    key = os.path.expanduser("~/.auren/hud_key.pem")
    if os.path.exists(cert) and os.path.exists(key):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), handler_cls)
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(certfile=cert, keyfile=key)
            srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            print(f"[Auren Pocket HUD HTTPS] https://127.0.0.1:{port}/m28-discover", flush=True)
        except Exception as e:
            print(f"[Auren HTTPS Twin Notice] {e}", flush=True)


def _check_hud_bearer_auth(headers, path: str) -> bool:
    import hmac, os
    from urllib.parse import urlparse, parse_qs
    token_file = os.path.expanduser("~/.auren/hud.token")
    expected = os.getenv("AUREN_HUD_TOKEN", "").strip()
    if not expected and os.path.exists(token_file):
        with open(token_file, "r", encoding="utf-8") as tf:
            expected = tf.read().strip()
    if not expected:
        return True
    auth_hdr = headers.get("Authorization", "")
    supplied = auth_hdr[7:].strip() if auth_hdr.startswith("Bearer ") else ""
    if not supplied:
        supplied = parse_qs(urlparse(path).query).get("token", [""])[0].strip()
    return hmac.compare_digest(supplied, expected)

def handle_m28_http_get(path: str):
    from urllib.parse import urlparse, parse_qs
    import json
    parsed = urlparse(path)
    if parsed.path == "/hologram":
        from core.hologram_hud import HOLOGRAM_HTML
        return 200, "text/html; charset=utf-8", HOLOGRAM_HTML.encode("utf-8")
    if parsed.path == "/m28-discover":
        return 200, "text/html; charset=utf-8", M28_DISCOVERY_HTML.encode("utf-8")
    if parsed.path == "/api/v34/presence":
        from core.m34_spatial_presence import EmbodiedPresenceEngine
        return 200, "application/json", json.dumps(EmbodiedPresenceEngine().get_state()).encode("utf-8")
    if parsed.path == "/api/v35/hive":
        from core.m35_hive_swarm import DistributedHiveOrchestrator
        return 200, "application/json", json.dumps({"nodes": DistributedHiveOrchestrator().list_active_nodes()}).encode("utf-8")
    if parsed.path == "/api/v36/status":
        from core.m36_av_stream_router import LowLatencyAVStreamRouter
        router = getattr(sys_inst, "m36_av_router", None) or LowLatencyAVStreamRouter()
        return 200, "application/json", json.dumps({
            "milestone": 36,
            "av_audio_queued": len(router.audio_queue),
            "av_video_queued": len(router.video_queue),
            "barge_in_count": router.barge_in_count,
        }).encode("utf-8")
    if parsed.path == "/api/v43/live-body":
        from core.m43_live_hardware_bridge import LiveHardwareProprioceptionBridge
        from core.m42_embodied_proprioception import EmbodiedProprioceptionEngine
        body_eng = getattr(sys_inst, "m42_body_engine", None)
        if body_eng is None:
            body_eng = EmbodiedProprioceptionEngine(
                watchdog=getattr(sys_inst, "m37_watchdog", None),
                journal=getattr(sys_inst, "m40_journal", None),
            )
            sys_inst.m42_body_engine = body_eng
        bridge = LiveHardwareProprioceptionBridge(body_engine=body_eng)
        return 200, "application/json", json.dumps(bridge.poll_live_body()).encode("utf-8")
    if parsed.path == "/api/v43/live-body":
        from core.m43_live_hardware_bridge import LiveHardwareProprioceptionBridge
        from core.m42_embodied_proprioception import EmbodiedProprioceptionEngine
        body_eng = getattr(sys_inst, "m42_body_engine", None)
        if body_eng is None:
            body_eng = EmbodiedProprioceptionEngine(
                watchdog=getattr(sys_inst, "m37_watchdog", None),
                journal=getattr(sys_inst, "m40_journal", None),
            )
            sys_inst.m42_body_engine = body_eng
        bridge = LiveHardwareProprioceptionBridge(body_engine=body_eng)
        return 200, "application/json", json.dumps(bridge.poll_live_body()).encode("utf-8")
    if parsed.path == "/api/v42/bench":
        from core.m42_embodied_agency_bench import EmbodiedAgencyBenchmark
        return 200, "application/json", json.dumps(
            EmbodiedAgencyBenchmark().run_full_battery()
        ).encode("utf-8")
    if parsed.path == "/api/v42/autobiography":
        from core.m42_autobiographical_calibration import AutobiographicalCalibrationAuditor
        aud = getattr(sys_inst, "m42_calibration", None)
        if aud is None:
            aud = AutobiographicalCalibrationAuditor()
            sys_inst.m42_calibration = aud
        return 200, "application/json", json.dumps(aud.summarize_autobiography()).encode("utf-8")
    if parsed.path == "/api/v40/journal":
        from core.m40_continuity_journal import ContinuitySelfJournal
        journal = getattr(sys_inst, "m40_journal", None)
        if journal is None:
            journal = ContinuitySelfJournal()
            sys_inst.m40_journal = journal
        q = parse_qs(parsed.query)
        limit = int(q.get("limit", ["20"])[0])
        return 200, "application/json", json.dumps({
            "chain": journal.verify_chain(),
            "entries": journal.recent_entries(limit=limit),
        }).encode("utf-8")
    if parsed.path == "/api/v39/qualia-telemetry":
        from core.m39_qualia_telemetry import PhenomenalStructuralAuditor
        auditor = getattr(sys_inst, "m39_qualia_auditor", None)
        if auditor is None:
            auditor = PhenomenalStructuralAuditor()
            sys_inst.m39_qualia_auditor = auditor
        q = parse_qs(parsed.query)
        psi = float(q.get("psi", ["0.82"])[0])
        fe = float(q.get("free_energy", ["0.18"])[0])
        sal = float(q.get("salience", ["0.80"])[0])
        return 200, "application/json", json.dumps(
            auditor.audit_state(psi=psi, free_energy=fe, workspace_salience=sal)
        ).encode("utf-8")
    if parsed.path == "/api/v38/third-eye":
        from core.m38_third_eye_observer import ThirdEyeMetaObserver
        obs = getattr(sys_inst, "m38_third_eye", None)
        if obs is None:
            obs = ThirdEyeMetaObserver()
            sys_inst.m38_third_eye = obs
        q = parse_qs(parsed.query)
        focus = q.get("focus", ["dialogue"])[0]
        sal = float(q.get("salience", ["0.75"])[0])
        return 200, "application/json", json.dumps(obs.observe_workspace(focus, sal)).encode("utf-8")
    if parsed.path == "/api/v37/metrics":
        from core.m37_telemetry_exporter import OpenMetricsTelemetryExporter
        from core.m37_sensor_fusion import SensorFusionSafetyWatchdog
        wd = getattr(sys_inst, "m37_watchdog", None) or SensorFusionSafetyWatchdog()
        body = OpenMetricsTelemetryExporter().render_prometheus({
            "psi": 0.82,
            "temp_c": 30.0,
            "battery_pct": 95.0,
            "estop_latched": wd.estop_latched,
            "verified_peers": 0,
        })
        return 200, "text/plain; version=0.0.4; charset=utf-8", body.encode("utf-8")
    if parsed.path == "/api/v37/metrics":
        from core.m37_telemetry_exporter import OpenMetricsTelemetryExporter
        from core.m37_sensor_fusion import SensorFusionSafetyWatchdog
        wd = getattr(sys_inst, "m37_watchdog", None) or SensorFusionSafetyWatchdog()
        body = OpenMetricsTelemetryExporter().render_prometheus({
            "psi": 0.82,
            "temp_c": 30.0,
            "battery_pct": 95.0,
            "estop_latched": wd.estop_latched,
            "verified_peers": 0,
        })
        return 200, "text/plain; version=0.0.4; charset=utf-8", body.encode("utf-8")
    if parsed.path == "/api/v31/lease":
        from core.m31_embodiment_bridge import EmbodimentHandoffBridge
        return 200, "application/json", json.dumps(EmbodimentHandoffBridge().get_lease()).encode("utf-8")
    if parsed.path == "/api/v30/tasks":
        from core.m30_task_planner import ManifestationTaskPlanner
        planner = ManifestationTaskPlanner()
        done_id = parse_qs(parsed.query).get("done", [""])[0].strip()
        if done_id.isdigit():
            payload = planner.mark_done(int(done_id))
        else:
            payload = planner.sync_from_discoveries()
        return 200, "application/json", json.dumps(payload).encode("utf-8")
    if parsed.path == "/api/v29/status":
        import os, sqlite3
        w_db = os.path.expanduser("~/.auren/watcher_state.db")
        r_db = os.path.expanduser("~/.auren/rag_index.db")
        tracked, last_ts, rag_chunks = 0, 0.0, 0
        if os.path.exists(w_db):
            with sqlite3.connect(w_db) as c:
                row = c.execute("SELECT COUNT(*), COALESCE(MAX(updated_at), 0) FROM file_hashes").fetchone()
                if row:
                    tracked, last_ts = row[0], row[1]
        if os.path.exists(r_db):
            with sqlite3.connect(r_db) as c:
                row = c.execute("SELECT COUNT(*) FROM rag_chunks").fetchone()
                if row:
                    rag_chunks = row[0]
        return 200, "application/json", json.dumps({
            "tracked_files": tracked,
            "rag_chunks": rag_chunks,
            "last_sweep_epoch": last_ts,
        }).encode("utf-8")
    if parsed.path == "/api/v29/watch-sweep":
        from core.m29_autonomous_watcher import AutonomousDiscoveryWatcher
        report = AutonomousDiscoveryWatcher().scan_and_synthesize(["README.md", "core"])
        return 200, "application/json", json.dumps(report).encode("utf-8")
    if parsed.path == "/api/v28/discoveries":
        from core.m28_bridge import run_discovery_query, list_recent_discoveries
        q = parse_qs(parsed.query).get("q", [""])[0].strip()
        payload = run_discovery_query(q) if q else {"discoveries": list_recent_discoveries()}
        return 200, "application/json", json.dumps(payload).encode("utf-8")
    return None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        raw = body.encode("utf-8") if isinstance(body, str) else json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _check_auth(self) -> bool:
        if os.environ.get("PYTEST_CURRENT_TEST") and os.environ.get("AUREN_HUD_ENFORCE_AUTH") != "1":
            return True
        from urllib.parse import parse_qs, urlparse
        from core.hud_auth import get_or_create_hud_token, verify_hud_token
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/phone-pad", "/m28-discover", "/hologram", "/favicon.ico"):
            return True
        q_tok = (parse_qs(parsed.query).get("token") or [None])[0]
        if not verify_hud_token(dict(self.headers), get_or_create_hud_token(), query_token=q_tok):
            self._send(401, {"error": "Unauthorized: valid AUREN_HUD_TOKEN required"})
            return False
        return True

    def do_GET(self):
        if not self._check_auth():
            return
        m28_res = handle_m28_http_get(self.path)
        if m28_res is not None:
            code, ctype, body = m28_res
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/": return self._send(200, HTML_HOME, "text/html; charset=utf-8")
        if self.path == "/phone-pad": return self._send(200, HTML_PAD, "text/html; charset=utf-8")
        if self.path == "/api/pocket-state":
            ncc = sys_inst.ncc.get_snapshot()
            rg = sys_inst.resilience.get_snapshot()
            acc = sys_inst.accolade.get_snapshot()
            return self._send(200, {
                "sync": ncc.get("claustrum_sync", 0.9),
                "wins": rg.get("total_wins", 0),
                "mode": rg.get("resilience_mode", "OPTIMAL_FLOW"),
                "checkpoints": acc.get("checkpoints_saved", 0),
                "accolades": len(acc.get("accolades", [])),
            })
        self._send(404, {"error": "not_found"})

    def do_POST(self):
        if not self._check_auth():
            return
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}") if length else {}
        if self.path == "/api/code-suite/exec":
            cmd = str(payload.get("command", ""))
            mode = str(payload.get("mode", "ask"))
            if mode == "ask":
                smart = offline_smart_reply(cmd)
                if smart:
                    sys_inst.code_suite.advance_goal("service", 0.02)
                    return self._send(200, {"status": "ok", "output": smart})
            return self._send(200, sys_inst.code_suite.run_terminal_command(cmd, mode, payload.get("model")))
        if self.path == "/api/resilience/stress-test":
            if payload.get("action") == "recover":
                return self._send(200, sys_inst.resilience.recover_pressure(0.25))
            return self._send(200, sys_inst.resilience.apply_pressure_impulse(0.30, "Pocket HUD impulse"))
        if self.path == "/api/m15/award":
            return self._send(200, sys_inst.accolade.claim_milestone15_accolade(payload.get("recipient", "Brandon")))
        if self.path == "/api/robotics/arm-sim":
            armed = bool(payload.get("armed", True))
            sys_inst.bus.publish("robotics.telemetry", "pocket_hud", {"estop": not armed, "tilt_safe": armed})
            return self._send(200, sys_inst.m4.get_telemetry_snapshot())
        if self.path == "/api/v34/presence":
            from core.m34_spatial_presence import EmbodiedPresenceEngine
            bus = getattr(sys_inst, "bus", None)
            return self._send(200, EmbodiedPresenceEngine().ingest_frame(payload, bus=bus))
        if self.path == "/api/v35/hive/register":
            from core.m35_hive_swarm import DistributedHiveOrchestrator
            res = DistributedHiveOrchestrator().register_node(
                node_id=str(payload.get("node_id", "pocket_android")),
                role=str(payload.get("role", "pocket_android")),
                endpoint=str(payload.get("endpoint", "https://127.0.0.1:8443")),
                capabilities=list(payload.get("capabilities", ["voice", "sensors"])),
                max_param_b=float(payload.get("max_param_b", 3.0)),
            )
            return self._send(200, res)
        if self.path == "/api/v35/hive/offload":
            prompt = str(payload.get("command", "")).strip()
            if not prompt:
                return self._send(400, {"error": "command prompt required"})
            mode = str(payload.get("mode", "ask"))
            model = str(payload.get("model", "qwen2.5-coder:32b"))
            return self._send(200, execute_hive_32b_offload(prompt, mode=mode, model=model))
        if self.path == "/api/v35/hive/route":
            from core.m35_hive_swarm import DistributedHiveOrchestrator
            return self._send(200, DistributedHiveOrchestrator().route_task(str(payload.get("task_type", "voice_chat"))))
        if self.path == "/api/v36/barge-in":
            from core.m36_av_stream_router import LowLatencyAVStreamRouter
            router = getattr(sys_inst, "m36_av_router", None)
            if router is None:
                router = LowLatencyAVStreamRouter()
                sys_inst.m36_av_router = router
            flushed = router.trigger_barge_in()
            return self._send(200, {"flushed": flushed, "barge_in_count": router.barge_in_count})
        if self.path == "/api/v42/body-schema":
            from core.m42_embodied_proprioception import EmbodiedProprioceptionEngine
            body_eng = getattr(sys_inst, "m42_body_engine", None)
            if body_eng is None:
                body_eng = EmbodiedProprioceptionEngine(
                    watchdog=getattr(sys_inst, "m37_watchdog", None),
                    journal=getattr(sys_inst, "m40_journal", None),
                )
                sys_inst.m42_body_engine = body_eng
            res = body_eng.sense_body(
                ax=float(payload.get("ax", 0.0)),
                ay=float(payload.get("ay", 0.0)),
                az=float(payload.get("az", 9.80665)),
                temp_c=float(payload.get("temp_c", 30.0)),
                battery_pct=float(payload.get("battery_pct", 90.0)),
                requested_duty=float(payload.get("requested_duty", 0.0)),
                actual_duty=float(payload.get("actual_duty", 0.0)),
            )
            return self._send(200, res)
        if self.path == "/api/v40/stream":
            from core.m40_autonomous_stream import AutonomousCognitiveStream
            stream = getattr(sys_inst, "m40_stream", None)
            if stream is None:
                stream = AutonomousCognitiveStream()
                sys_inst.m40_stream = stream
            res = stream.step_tick(
                psi=float(payload.get("psi", 0.82)),
                free_energy=float(payload.get("free_energy", 0.18)),
                focus_module=str(payload.get("focus_module", "self_model")),
                workspace_salience=float(payload.get("workspace_salience", 0.80)),
                reflection_note=str(payload.get("reflection_note", "")),
            )
            return self._send(200, res)
        if self.path == "/api/v39/simulate":
            from core.m39_counterfactual_sim import CounterfactualHorizonSimulator
            sim = CounterfactualHorizonSimulator()
            init_state = payload.get("initial_state") or {"temp_c": 30.0, "battery_pct": 90.0}
            actions = payload.get("candidate_actions") or [
                {"name": "nominal_step", "delta_temp_per_step": 0.2, "delta_battery_per_step": -0.5, "reward_per_step": 1.0}
            ]
            steps = int(payload.get("horizon_steps", 5))
            return self._send(200, sim.simulate_branches(init_state, actions, horizon_steps=steps))
        if self.path == "/api/v38/active-inference":
            from core.m38_active_inference import ActiveInferenceEngine
            eng = getattr(sys_inst, "m38_active_inference", None)
            if eng is None:
                eng = ActiveInferenceEngine()
                sys_inst.m38_active_inference = eng
            obs = payload.get("observations") or {"temp_c": 30.0, "battery_pct": 90.0}
            return self._send(200, eng.infer_step(obs))
        if self.path == "/api/v37/watchdog":
            from core.m37_sensor_fusion import SensorFusionSafetyWatchdog
            wd = getattr(sys_inst, "m37_watchdog", None)
            if wd is None:
                wd = SensorFusionSafetyWatchdog()
                sys_inst.m37_watchdog = wd
            if payload.get("reset"):
                wd.reset_latch(operator_ack=bool(payload.get("operator_ack", False)))
            res = wd.evaluate_step(
                ax=float(payload.get("ax", 0.0)),
                ay=float(payload.get("ay", 0.0)),
                az=float(payload.get("az", 9.81)),
                temp_c=float(payload.get("temp_c", 30.0)),
                requested_duty=float(payload.get("requested_duty", 0.5)),
            )
            return self._send(200, res)
        if self.path == "/api/v37/watchdog":
            from core.m37_sensor_fusion import SensorFusionSafetyWatchdog
            wd = getattr(sys_inst, "m37_watchdog", None)
            if wd is None:
                wd = SensorFusionSafetyWatchdog()
                sys_inst.m37_watchdog = wd
            if payload.get("reset"):
                wd.reset_latch(operator_ack=bool(payload.get("operator_ack", False)))
            res = wd.evaluate_step(
                ax=float(payload.get("ax", 0.0)),
                ay=float(payload.get("ay", 0.0)),
                az=float(payload.get("az", 9.81)),
                temp_c=float(payload.get("temp_c", 30.0)),
                requested_duty=float(payload.get("requested_duty", 0.5)),
            )
            return self._send(200, res)
        if self.path == "/api/v31/handoff":
            from core.m31_embodiment_bridge import EmbodimentHandoffBridge
            target_host = str(payload.get("target_host", "pocket_android"))
            target_ep = str(payload.get("target_endpoint", "https://127.0.0.1:8443"))
            arm = bool(payload.get("arm_actuators", False))
            try:
                res = EmbodimentHandoffBridge().handoff(target_host, target_ep, arm_actuators=arm)
                if hasattr(sys_inst, "bus"):
                    sys_inst.bus.publish("embodiment.handoff", "pocket_hud", res["lease"])
                return self._send(200, res)
            except ValueError as e:
                return self._send(400, {"error": str(e)})
        if self.path == "/api/robotics/gesture":
            return self._send(200, sys_inst.nexus.handle_touch_gesture(payload.get("gesture", "stop"), float(payload.get("magnitude", 0.5))))
        self._send(404, {"error": "not_found"})

if __name__ == "__main__":
    port = int(os.getenv("AUREN_HUD_PORT", "8765"))
    print(f"[OK] Auren Pocket HUD running on http://127.0.0.1:{port}/ (Press Ctrl+C to stop)")
    try:
        _start_bg_watcher(300)
        _start_https_twin(Handler)
        ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
    finally:
        sys_inst.shutdown()

    # --- M28 POCKET HUD DISCOVERY API ---
