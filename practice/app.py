import argparse
import json
import logging
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from logging.handlers import RotatingFileHandler
from urllib.parse import urlsplit

import study

LOG = logging.getLogger("ai103.practice")
WEB = study.ROOT / "web"
ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}


class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "time": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "event": record.getMessage(),
            **getattr(record, "details", {}),
        }
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry)


def configure_logging():
    study.DATA.mkdir(parents=True, exist_ok=True)
    log_file = RotatingFileHandler(study.DATA / "practice.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8")
    log_file.setFormatter(JsonFormatter())
    LOG.addHandler(log_file)
    LOG.setLevel(logging.INFO)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        # Structured request records are emitted after dispatch.
        return

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def reply(self, status, content, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.send_header("X-Request-ID", self.request_id)
        self.end_headers()
        self.wfile.write(content)

    def json_reply(self, status, payload):
        self.reply(status, json.dumps(payload).encode("utf-8"), "application/json")

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192 or self.headers.get_content_type() != "application/json":
                raise ValueError
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, UnicodeError):
            raise study.UserError("Send a valid JSON object.") from None
        return body

    def handle_request(self):
        self.request_id = uuid.uuid4().hex[:12]
        started = time.monotonic()
        path = urlsplit(self.path).path
        route = "/api/session/:id" if path.startswith("/api/session/") else path
        details = {"request_id": self.request_id, "method": self.command, "route": route[:100]}
        status = 500
        try:
            host = self.headers.get("Host", "")
            allowed_hosts = {f"{name}:{self.server.server_port}" for name in ("127.0.0.1", "localhost")}
            origin = self.headers.get("Origin")
            if host not in allowed_hosts or (origin and origin != f"http://{host}"):
                status = 403
                self.json_reply(status, {"error": "Open the app using its local address.", "request_id": self.request_id})
            elif self.command == "GET" and path in ASSETS:
                filename, content_type = ASSETS[path]
                status = 200
                self.reply(status, (WEB / filename).read_bytes(), content_type)
            elif self.command == "GET" and path.startswith("/lesson/"):
                lesson = path.removeprefix("/lesson/")
                skill = study.SKILLS.get("lesson-" + lesson)
                if skill is None:
                    status = 404
                    self.json_reply(status, {"error": "Lesson not found.", "request_id": self.request_id})
                else:
                    status = 200
                    self.reply(status, (study.ROOT.parent / skill["source"]).read_bytes(), "text/plain")
            else:
                data = self.read_json() if self.command == "POST" else {}
                status, result = self.dispatch(path, data)
                self.json_reply(status, result)
        except study.UserError as exc:
            status = 400
            self.json_reply(status, {"error": str(exc), "request_id": self.request_id})
        except (BrokenPipeError, ConnectionResetError):
            status = 499
        except Exception:
            LOG.exception("request_failed", extra={"details": details})
            status = 500
            try:
                self.json_reply(status, {"error": "Something went wrong. Check the local log.", "request_id": self.request_id})
            except (BrokenPipeError, ConnectionResetError):
                pass
        finally:
            LOG.info("request", extra={"details": {**details, "status": status, "milliseconds": round((time.monotonic() - started) * 1000, 1)}})

    def dispatch(self, path, data):
        with study.transaction() as db:
            study.expire_sessions(db)
        with study.transaction() as db:
            if self.command == "GET":
                if path == "/api/health":
                    health = study.health(db)
                    return (200 if health["ok"] else 503), health
                if path == "/api/overview":
                    return 200, study.overview(db)
                if path.startswith("/api/session/"):
                    return 200, study.session_view(db, path.rsplit("/", 1)[1])
            else:
                if path == "/api/start":
                    sid = study.start(db, data)
                    return 200, study.session_view(db, sid)
                if path == "/api/target":
                    study.set_target(db, data.get("target"))
                    return 200, study.overview(db)
                if path == "/api/archive":
                    study.archive_assessment(db, data.get("id"))
                    return 200, study.overview(db)
                if path == "/api/note":
                    study.save_note(db, data)
                    return 200, study.overview(db)
                if path.startswith("/api/session/"):
                    sid = path.rsplit("/", 1)[1]
                    study.expire_sessions(db)
                    study.action(db, sid, data)
                    return 200, study.session_view(db, sid)
        return 404, {"error": "This page could not be found.", "request_id": self.request_id}


def main():
    parser = argparse.ArgumentParser(description="Run the local AI-103 practice app.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--check", action="store_true", help="Validate the bank and local database and exit.")
    args = parser.parse_args()
    configure_logging()
    study.initialize()
    if args.check:
        with study.transaction() as db:
            result = study.health(db)
        print(json.dumps(result, indent=2))
        return int(not result["ok"])
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"AI-103 Practice  http://127.0.0.1:{server.server_port}", flush=True)
        print(f"Logs  {study.DATA / 'practice.log'}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            LOG.info("shutdown")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
