import sqlite3
from datetime import datetime
from pathlib import Path

db_path = Path("~/.auren/persistent_self_model.db").expanduser()
if not db_path.exists():
    print("No database found yet at", db_path)
    raise SystemExit(0)

with sqlite3.connect(str(db_path)) as conn:
    print("=== RECENT MULTIMODAL SENSORY TIMELINE ===")
    try:
        rows = conn.execute(
            "SELECT modality, intensity, detail, created_at FROM sensory_timeline ORDER BY id DESC LIMIT 12"
        ).fetchall()
        for mod, inten, det, ts in rows:
            t_str = datetime.fromtimestamp(ts).strftime("%H:%M:%S")
            print(f"[{t_str}] {mod.upper():12s} | intensity={inten:.2f} | {det}")
    except sqlite3.OperationalError:
        print("(sensory_timeline table not populated yet)")

    print("\n=== CONSOLIDATED SEMANTIC RULES ===")
    try:
        rules = conn.execute(
            "SELECT tag, summary, support_count FROM semantic_rules ORDER BY updated_at DESC LIMIT 10"
        ).fetchall()
        for tag, summary, cnt in rules:
            print(f"[{tag}] (x{cnt}) {summary}")
    except sqlite3.OperationalError:
        print("(semantic_rules table not populated yet)")
