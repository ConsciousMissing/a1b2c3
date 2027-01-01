import time
from pathlib import Path
from core import AurenBridgeHub, format_bridge_status

hub = AurenBridgeHub()
while True:
    status = format_bridge_status()
    with open("bridges.log", "a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + status + chr(10))
    if hub.sleep.can_consolidate() and Path("bridges.log").exists():
        lines = Path("bridges.log").read_text().splitlines()[-20:]
        hub.sleep.export_lora_episodes([{"prompt": "Summarize device allostasis", "response": l} for l in lines])
    time.sleep(30)
