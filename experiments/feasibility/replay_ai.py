"""Loopback transport test. The canned JSON is authored here, not model output."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import subprocess
from threading import Thread

class Replay(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert body == {"lemma": "vziať"}
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{}' if self.path == "/invalid" else
                         json.dumps({"judgment": "uncertain"}).encode())

with HTTPServer(("127.0.0.1", 0), Replay) as server:
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        subprocess.run(["runghc", str(Path(__file__).with_name("Replay.hs")), base], check=True)
    finally:
        server.shutdown()
        worker.join()
