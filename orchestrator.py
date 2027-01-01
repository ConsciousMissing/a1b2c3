import asyncio
import json
import os
import random
import threading
import time
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from auren_mind import AurenMind

LOG_FILE = Path(os.getenv("AUREN_LOG_FILE", "auren_live.log"))
if not LOG_FILE.exists():
    LOG_FILE.write_text("[SYSTEM_BOOT] Auren M28 initialized and watching live telemetry log.\n", encoding="utf-8")

mind = AurenMind()
REJECTED_COOLDOWN = {}  # title -> timestamp until suppressed

LATEST_STATE = {
    "state": "HARMONIOUS",
    "status": "HARMONIOUS",
    "brain": "Watching live log & synthesizing insights",
    "heart": "Homeostasis: Calm & Balanced",
    "soul": "Serving Human-AI Harmony",
    "senses": f"Tailing {LOG_FILE.name}",
    "proposals": []
}

PROACTIVE_SUGGESTIONS = [
    ("Workflow_Advisor", "Insight: Batching SQLite writes reduces mobile flash storage wear and lowers latency by ~40%."),
    ("Battery_Homeostasis", "Suggestion: Throttle background polling intervals when device battery drops below 25%."),
    ("Memory_Hygiene", "Insight: Pruning resolved counter-goals older than 7 days keeps semantic search instant."),
    ("Security_Posture", "Suggestion: Rotate local API tokens periodically and keep AST sandboxing strict.")
]

def get_live_cards():
    rows = mind.memory.conn.execute(
        "SELECT task_id, title, proposed_solution, occurrence_count, status FROM counter_goals WHERE status != 'REJECTED' ORDER BY updated_at DESC LIMIT 6"
    ).fetchall()
    return [dict(r) for r in rows]

class AurenHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        if self.path == "/api/state":
            state_copy = {**LATEST_STATE, "proposals": get_live_cards()}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(json.dumps(state_copy).encode("utf-8"))
            return
        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}

        if self.path == "/api/ask":
            query = data.get("prompt", "").strip()
            has_api = bool(os.getenv("OPENAI_API_KEY") or os.getenv("LLM_BASE_URL"))
            if has_api and query:
                res = asyncio.run(mind.perceive_and_act("Voice_Command", f"Human asked: {query}"))
                reply = res.get("insight", res.get("summary", "Processed your request."))
            else:
                goal_id = f"voice_{abs(hash(query + str(time.time()))) % 100000}"
                mind.memory.upsert_counter_goal({
                    "task_id": goal_id,
                    "title": f"Voice Request: {query[:36]}",
                    "bottleneck_type": "INSIGHT",
                    "proposed_solution": f"Auren received verbal task: {query}",
                    "acceptance_criteria": "Completed in harmony with human operator",
                    "estimated_roi_score": 9.5
                })
                reply = f"I heard you say: {query}. Added to my active board and ready to assist."
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"reply": reply}).encode("utf-8"))
            return

        if self.path == "/api/action":
            act = data.get("action")
            now = time.time()
            with mind.memory.conn:
                if act == "approve_all":
                    mind.memory.conn.execute(
                        "UPDATE counter_goals SET status = 'APPROVED', updated_at = datetime('now') WHERE status != 'REJECTED'"
                    )
                elif act == "reject_all":
                    rows = mind.memory.conn.execute("SELECT title FROM counter_goals WHERE status != 'REJECTED'").fetchall()
                    for r in rows:
                        REJECTED_COOLDOWN[r["title"]] = now + 600
                    mind.memory.conn.execute(
                        "UPDATE counter_goals SET status = 'REJECTED', updated_at = datetime('now') WHERE status != 'REJECTED'"
                    )
                elif act == "approve" and "task_id" in data:
                    mind.memory.conn.execute(
                        "UPDATE counter_goals SET status = 'APPROVED', updated_at = datetime('now') WHERE task_id = ?",
                        (data["task_id"],)
                    )
                elif act == "reject" and "task_id" in data:
                    row = mind.memory.conn.execute("SELECT title FROM counter_goals WHERE task_id = ?", (data["task_id"],)).fetchone()
                    if row:
                        REJECTED_COOLDOWN[row["title"]] = now + 600
                    mind.memory.conn.execute(
                        "UPDATE counter_goals SET status = 'REJECTED', updated_at = datetime('now') WHERE task_id = ?",
                        (data["task_id"],)
                    )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"ok": True, "proposals": get_live_cards()}).encode("utf-8"))

def start_http(port=8028):
    server = ThreadingHTTPServer(("127.0.0.1", port), AurenHandler)
    print(f"[Auren M28] Live Log + Voice Cortex running on http://127.0.0.1:{port}")
    server.serve_forever()

async def cognitive_loop():
    global LATEST_STATE
    has_api = bool(os.getenv("OPENAI_API_KEY") or os.getenv("LLM_BASE_URL"))
    last_pos = 0

    while True:
        new_lines = []
        if LOG_FILE.exists():
            with LOG_FILE.open("r", encoding="utf-8", errors="ignore") as f:
                f.seek(last_pos)
                new_lines = [line.strip() for line in f.readlines() if line.strip()]
                last_pos = f.tell()

        now = time.time()
        if new_lines:
            module = "Live_Log_Stream"
            log_entry = " | ".join(new_lines[-3:])
        else:
            available = [
                (m, l) for m, l in PROACTIVE_SUGGESTIONS
                if REJECTED_COOLDOWN.get(f"{m}: {l.split(':')[0]}", 0) < now
            ]
            if not available:
                await asyncio.sleep(4.0)
                continue
            module, log_entry = random.choice(available)

        if has_api:
            result = await mind.perceive_and_act(module, log_entry)
        else:
            goal_id = f"m28_{abs(hash(log_entry)) % 100000}"
            title = f"{module}: {log_entry.split(':')[0]}"
            if REJECTED_COOLDOWN.get(title, 0) < now:
                status_msg = mind.memory.upsert_counter_goal({
                    "task_id": goal_id,
                    "title": title,
                    "bottleneck_type": "INSIGHT",
                    "proposed_solution": log_entry,
                    "acceptance_criteria": "Reviewed by human operator",
                    "estimated_roi_score": 9.3
                })
            else:
                status_msg = "COOLDOWN"
            result = {
                "type": "PROACTIVE_INSIGHT",
                "module": module,
                "status": "HARMONIOUS",
                "summary": f"{title} ({status_msg})",
                "insight": log_entry
            }

        cards = get_live_cards()
        is_safe = result["status"] in ("SAFE_MODE_ENGAGED", "SAFE_MODE")
        LATEST_STATE = {
            **result,
            "state": "SAFE_MODE" if is_safe else "HARMONIOUS",
            "brain": f"{'LLM' if has_api else 'Insight'} Engine · {module}",
            "heart": "Coping Reset Engaged" if is_safe else "Homeostasis: Calm & Balanced",
            "soul": "Serving Human-AI Harmony",
            "senses": f"Watching {LOG_FILE.name} ({len(cards)} active cards)",
            "proposals": cards
        }
        await asyncio.sleep(30.0)

async def main():
    threading.Thread(target=start_http, args=(8028,), daemon=True).start()
    await cognitive_loop()

if __name__ == "__main__":
    asyncio.run(main())
