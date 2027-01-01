from pathlib import Path
from .hub import AurenBridgeHub

def format_bridge_status():
    h = AurenBridgeHub()
    s = h.step()
    b = s["budget"]
    m = h.dev.compute_merkle_root(Path("."))[:12]
    return f"[BRIDGES] State={b['state']} | Psi={b.get('psi')} | Gain={b.get('gain')} | Adenosine={b.get('adenosine')} | FPS={b['slam_fps']} | Route={s['route']['mode']} | Merkle={m}"
