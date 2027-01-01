"""Walk around the village in the browser:  python3 tools/walk.py   then open http://localhost:8123
Only this computer can open it. Stop it with Ctrl+C. Another port: python3 tools/walk.py 8200"""
import http.server, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; KIT = ROOT / "projects/_story-kit"; MAP = ROOT / "projects/_village-map/assets/village.glb"
class Page(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".glb": "model/gltf-binary", ".json": "application/json"}
    def __init__(s, *a, **k): super().__init__(*a, directory=str(KIT), **k)
    def translate_path(s, p):
        q = p.split("?")[0]
        return str(KIT / "walk.html") if q == "/" else str(MAP) if q == "/assets/village.glb" else super().translate_path(p)
    def end_headers(s): s.send_header("Cache-Control", "no-cache"); super().end_headers()
    def log_message(s, *a): pass
if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8123
    print(f"Open http://localhost:{port}", flush=True); http.server.ThreadingHTTPServer(("127.0.0.1", port), Page).serve_forever()
