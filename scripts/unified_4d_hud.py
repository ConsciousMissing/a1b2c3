import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.hud_m28_adapter import RUNTIME

class Unified4DHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        target = "/avatar-4d" if self.path == "/" else self.path
        res = RUNTIME.handle_http(target)
        if res is None:
            self.send_response(404)
            self.end_headers()
            return
        code, ctype, body = res
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    RUNTIME.ensure_started()
    server = HTTPServer(("127.0.0.1", port), Unified4DHandler)
    print(f"Unified 4D Hologram, Radar & Dialogue HUD live at http://127.0.0.1:{port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        RUNTIME.ncc.stop()
