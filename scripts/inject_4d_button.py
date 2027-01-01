from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BADGE_SNIPPET = (
    '<a href="/avatar-4d" style="position:fixed;bottom:14px;right:14px;z-index:9999;'
    'background:linear-gradient(135deg,#d4af37,#00e5ff);color:#000;font-family:monospace;'
    'font-weight:bold;padding:10px 14px;border-radius:20px;text-decoration:none;'
    'box-shadow:0 0 14px rgba(0,229,255,0.45)">4D AVATAR</a></body>'
)

for fname in ("termux_hud.py", "web_hud.py"):
    p = ROOT / fname
    if not p.exists():
        print(f"{fname} not found (skipping).")
        continue
    txt = p.read_text()
    if "4D AVATAR" in txt:
        print(f"{fname} already has 4D launcher button.")
        continue
    if "</body>" in txt:
        p.write_text(txt.replace("</body>", BADGE_SNIPPET, 1))
        print(f"Injected 4D Hologram launcher button into {fname}")
    else:
        print(f"{fname} uses external templates; /avatar-4d route is active.")
