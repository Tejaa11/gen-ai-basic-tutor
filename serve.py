"""Run Python Study Desk on loopback using the Python standard library."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from urllib.parse import urlsplit

from chatbots import INDEX, ROOT, SOURCES, answer

STATIC = {"assets/chat.js", "assets/style.css"}
for project, paths in SOURCES.items():
    STATIC.update(f"{project}/{path}" for path in ["index.html", *paths])


class Handler(BaseHTTPRequestHandler):
    def send_content(self, data, mime, status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path.lstrip("/")
        if not path:
            path = "basic-tutor"
        if path in INDEX:
            self.send_response(301)
            self.send_header("Location", "/" + path + "/")
            self.end_headers()
            return
        if not path or path.endswith("/"):
            path += "index.html"
        if path not in STATIC:
            return self.send_error(404)
        self.send_content((ROOT / path).read_bytes(), mimetypes.guess_type(path)[0] or "text/plain")

    def do_POST(self):
        if self.path != "/api/chat":
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 8192:
                return self.send_error(413)
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError
            project = data.get("project")
            if not isinstance(project, str) or project not in INDEX:
                raise ValueError
            values = [data.get(key, "") for key in ("question", "topic", "practice")]
            if not all(isinstance(v, str) and len(v) <= 500 for v in values) or not values[0].strip():
                raise ValueError
        except (ValueError, UnicodeError):
            return self.send_error(400)
        result = answer(project, values[0].strip(), *values[1:], generate=data.get("generate") is True)
        self.send_content(json.dumps(result).encode(), "application/json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8761)
    port = parser.parse_args().port
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"Open http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
