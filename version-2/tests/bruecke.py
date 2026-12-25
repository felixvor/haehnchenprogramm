"""Zeigt die Oberfläche im normalen Browser, mit echter Datenbank und falschem Drucker.
Nur für Tests und Entwicklung; das fertige Programm hat keinen Server."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from haehnchen.pfade import WURZEL


def starte(api, port=0):
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self._senden((WURZEL / "ui/dist/index.html").read_bytes(), "text/html; charset=utf-8")

        def do_POST(self):
            args = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self._senden(json.dumps(getattr(api, self.path.rsplit("/", 1)[1])(*args)).encode(), "application/json")

        def _senden(self, daten, art):
            self.send_response(200); self.send_header("Content-Type", art); self.end_headers(); self.wfile.write(daten)

        def log_message(self, *a): pass

    s = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s
