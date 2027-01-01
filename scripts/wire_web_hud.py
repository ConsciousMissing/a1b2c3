from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def patch_web_hud():
    p = ROOT / "web_hud.py"
    if not p.exists():
        print("web_hud.py not found in root (skipping).")
        return
    txt = p.read_text()
    if "hud_m28_adapter" in txt:
        print("web_hud.py already wired.")
        return
    p.with_suffix(".py.bak").write_text(txt)
    addon = """

# --- M28 4D Hologram & Multimodal Routes ---
try:
    from fastapi import Request
    from fastapi.responses import Response
    from core.hud_m28_adapter import RUNTIME as _M28_WEB_RT

    @app.get("/avatar-4d")
    @app.get("/api/m28/{action}")
    async def _m28_bridge(request: Request, action: str = ""):
        raw = request.url.path + ("?" + request.url.query if request.url.query else "")
        res = _M28_WEB_RT.handle_http(raw)
        if res is None:
            return Response(status_code=404)
        return Response(content=res[2], media_type=res[1])
except Exception:
    pass
"""
    p.write_text(txt + addon)
    print("Wired /avatar-4d and /api/m28/* into web_hud.py")

if __name__ == "__main__":
    patch_web_hud()
