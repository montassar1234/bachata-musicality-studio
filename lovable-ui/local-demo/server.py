"""Serveur de démonstration : fichiers statiques + proxy vers l’API FastAPI."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
BACKEND = "http://127.0.0.1:8000"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):  # noqa: N802
        if self.path.startswith("/api/"):
            self.proxy_to_backend()
        else:
            super().do_GET()

    def do_POST(self):  # noqa: N802
        if self.path.startswith("/api/"):
            self.proxy_to_backend()
        else:
            self.send_error(405)

    def proxy_to_backend(self):
        target = BACKEND + self.path[len("/api"):]
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length) if length else None
        headers = {}
        for key in ("Content-Type", "Accept"):
            if self.headers.get(key):
                headers[key] = self.headers[key]
        request = Request(target, data=body, headers=headers, method=self.command)
        try:
            with urlopen(request, timeout=180) as response:
                payload = response.read()
                self.send_response(response.status)
                self.send_header("Content-Type", response.headers.get("Content-Type", "application/octet-stream"))
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        except HTTPError as error:
            payload = error.read()
            self.send_response(error.code)
            self.send_header("Content-Type", error.headers.get("Content-Type", "application/json"))
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except URLError as error:
            self.send_error(502, f"Backend FastAPI inaccessible : {error.reason}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 5173), Handler)
    print("Interface locale : http://127.0.0.1:5173")
    print("Proxy API : /api/* -> http://127.0.0.1:8000/*")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
