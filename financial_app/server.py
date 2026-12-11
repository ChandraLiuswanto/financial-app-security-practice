"""Tiny web server for the practice app. Standard library only."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import config, db
from .routes import ROUTES

HERE = Path(__file__).parent
FILES = {
    "/": ("templates/index.html", "text/html"),
    "/static/app.js": ("static/app.js", "text/javascript"),
    "/static/style.css": ("static/style.css", "text/css"),
}
MAX_BODY = 10_000


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_any(self, method):
        url = urlparse(self.path)
        if method == "GET" and url.path in FILES:
            name, kind = FILES[url.path]
            return self.reply(200, (HERE / name).read_bytes(), kind)
        route = ROUTES.get((method, url.path))
        if route is None:
            return self.reply(404, {"message": "Not found."})
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            return self.reply(413, {"message": "Request too large."})
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self.reply(400, {"message": "Send JSON."})
        auth = self.headers.get("Authorization", "")
        req = {
            "query": {k: v[0] for k, v in parse_qs(url.query).items()},
            "body": body if isinstance(body, dict) else {},
            "token": auth.removeprefix("Bearer ").strip() or None,
        }
        self.reply(*route(req))

    def do_GET(self):
        self.handle_any("GET")

    def do_POST(self):
        self.handle_any("POST")


def main():
    db.init_db()
    print(f"Open http://{config.HOST}:{config.PORT}  (Ctrl+C to stop)")
    ThreadingHTTPServer((config.HOST, config.PORT), Handler).serve_forever()
