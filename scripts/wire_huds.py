from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def patch_termux_hud():
    p = ROOT / "termux_hud.py"
    if not p.exists():
        print("termux_hud.py not found in root (skipping).")
        return
    txt = p.read_text()
    if "hud_m28_adapter" in txt:
        print("termux_hud.py already wired.")
        return
    p.with_suffix(".py.bak").write_text(txt)
    hook = (
        "\n# --- M28 4D Hologram & Multimodal Hook ---\n"
        "try:\n"
        "    from core.hud_m28_adapter import RUNTIME as _M28_RT\n"
        "except Exception:\n"
        "    _M28_RT = None\n"
    )
    target = "def do_GET(self):"
    inject = (
        "def do_GET(self):\n"
        "        if _M28_RT is not None:\n"
        "            _res = _M28_RT.handle_http(self.path)\n"
        "            if _res is not None:\n"
        "                self.send_response(_res[0])\n"
        "                self.send_header('Content-Type', _res[1])\n"
        "                self.end_headers()\n"
        "                self.wfile.write(_res[2])\n"
        "                return\n"
    )
    if target in txt:
        p.write_text(hook + txt.replace(target, inject, 1))
        print("Wired /avatar-4d and /api/m28/* into termux_hud.py")

if __name__ == "__main__":
    patch_termux_hud()
