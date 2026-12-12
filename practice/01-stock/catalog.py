import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
from urllib.parse import urlsplit, parse_qs

class Breaker:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.failures = 0
        self.until = None

    def read(self, fetch):
        if self.until is not None and self.clock() < self.until:
            return None, "open"
        try:
            value = fetch()
        except (OSError, ValueError):
            self.failures += 1
            if self.failures >= 2:
                self.until = self.clock() + 3
            return None, "unavailable"
        self.failures = 0
        self.until = None
        return value, "fresh"

breaker = Breaker()

def lookup(mode, book):
    try:
        with urlopen(f"http://127.0.0.1:8411/{mode}/{book}",timeout=.18) as r:
            payload = json.load(r)
    except HTTPError as exc:
        if exc.code == 404:
            return {"missing": True}
        raise
    if not isinstance(payload, dict) or type(payload.get("left")) is not int:
        raise ValueError("bad stock response")
    return payload

class Catalog(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = urlsplit(self.path)
        book = parts.path.removeprefix("/catalog/")
        if not parts.path.startswith("/catalog/") or book not in ("1", "2"):
            self.send_error(404)
            return
        mode = "slow" if parse_qs(parts.query).get("slow") == ["1"] else "stock"
        stock, state = breaker.read(lambda: lookup(mode, book))
        left = stock.get("left") if stock else None
        body = json.dumps({"id": book, "title": "Web" if book=="1" else "Go",
                           "stock": left, "state": "missing" if stock and stock.get("missing") else state,
                           "canBorrow": left is not None and left > 0}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer(("127.0.0.1",8410),Catalog).serve_forever()
