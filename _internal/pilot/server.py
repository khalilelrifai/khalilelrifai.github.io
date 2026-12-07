"""Authenticated, loopback-only ABR dispatch dashboard. Python standard library."""
import argparse
from base64 import b64decode
from binascii import Error as Base64Error
from contextlib import closing
import getpass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import sqlite3
from urllib.parse import parse_qs, urlsplit
from model import SERVICE_NAMES, SOURCES, Conflict, connect, dashboard, local_day, normalize, save_job, save_traffic, validate_settings

HERE = Path(__file__).resolve().parent
ASSETS = {"/": ("index.html","text/html; charset=utf-8"), "/pilot.css": ("pilot.css","text/css; charset=utf-8"),
          "/pilot.js": ("pilot.js","application/javascript; charset=utf-8")}


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(5)
        super().setup()

    def log_message(self, *args):
        pass

    def reply(self, status, payload=b"", kind="text/plain; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control","no-store, private")
        self.send_header("X-Robots-Tag","noindex, nofollow, noarchive")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'")
        if status == 401:
            self.send_header("WWW-Authenticate",'Basic realm="ABR private pilot", charset="UTF-8"')
        self.end_headers()
        if payload:
            self.wfile.write(payload)

    def json_reply(self, status, data):
        self.reply(status,json.dumps(data).encode(), "application/json; charset=utf-8")

    def authorize(self):
        if self.headers.get("Host") != self.server.host or self.headers.get("Sec-Fetch-Site") == "cross-site":
            self.reply(403, b"Local access only.")
            return False
        auth = self.headers.get("Authorization","")
        try:
            candidate = b64decode(auth.removeprefix("Basic "),validate=True) if auth.startswith("Basic ") else b""
        except Base64Error:
            candidate = b""
        if not secrets.compare_digest(candidate,self.server.credential):
            self.reply(401,b"Owner or dispatch sign-in required.")
            return False
        return True

    def do_GET(self):
        if not self.authorize():
            return
        url = urlsplit(self.path)
        if url.path in ASSETS and not url.query:
            filename,kind = ASSETS[url.path]
            return self.reply(200,(HERE / filename).read_bytes(),kind)
        if url.path == "/internal/setup" and not url.query:
            return self.json_reply(200,{"token":self.server.csrf,"day":local_day(),"periods":self.server.settings["periods"],
                                        "service_names":SERVICE_NAMES,"sources":SOURCES})
        if url.path == "/internal/dashboard":
            try:
                query = parse_qs(url.query, max_num_fields=4, strict_parsing=True)
                if set(query) != {"start","end","service","period"} or any(len(v)!=1 for v in query.values()):
                    raise ValueError("Choose the four dashboard filters.")
                with closing(connect(self.server.db)) as db:
                    result = dashboard(db,self.server.settings,**{k:v[0] for k,v in query.items()})
                return self.json_reply(200,result)
            except ValueError as error:
                return self.json_reply(400,{"error":str(error)})
            except sqlite3.Error:
                return self.json_reply(503,{"error":"The local database is unavailable."})
        self.reply(404,b"Unknown dashboard resource.")

    def do_POST(self):
        if not self.authorize():
            return
        if (self.headers.get("Origin") != "http://" + self.server.host
                or not secrets.compare_digest(self.headers.get("X-ABR-Token","").encode(),self.server.csrf.encode())):
            return self.reply(403,b"Submission must come from the signed-in dashboard.")
        if self.path not in ("/internal/jobs","/internal/traffic"):
            return self.reply(404,b"Unknown dashboard resource.")
        try:
            length = int(self.headers.get("Content-Length","0"))
            if self.headers.get("Content-Type") != "application/json" or self.headers.get("Transfer-Encoding") or not 0 < length <= 16384:
                raise ValueError("Submit a valid JSON form.")
            body = json.loads(self.rfile.read(length))
            with closing(connect(self.server.db)) as db:
                if self.path == "/internal/jobs":
                    result = save_job(db,normalize(body,self.server.settings))
                    return self.json_reply(200,{"reference":result["reference"]})
                save_traffic(db,body)
            return self.json_reply(200,{"saved":True})
        except Conflict as error:
            return self.json_reply(409,{"error":str(error)})
        except (TypeError, AttributeError, ValueError, UnicodeError):
            return self.json_reply(400,{"error":"Invalid form. Check required values, dates and offer restrictions."})
        except sqlite3.Error:
            return self.json_reply(503,{"error":"The local database is unavailable."})


def create_server(port, settings, state, password):
    if len(password) < 16:
        raise ValueError("Set a unique password with at least 16 characters.")
    state = state.expanduser().resolve()
    project = HERE.parents[1] if HERE.parent.name == "_internal" else HERE
    if state.is_relative_to(project):
        raise ValueError("Keep the pilot database outside the Git checkout.")
    state.mkdir(mode=0o700, parents=True,exist_ok=True)
    if os.name == "posix" and state.stat().st_mode & 0o077:
        raise ValueError("The pilot state directory must be private (chmod 700).")
    db = state / "pilot.sqlite3"
    if db.is_symlink():
        raise ValueError("Use a regular private database path.")
    fd = os.open(db,os.O_CREAT | os.O_WRONLY,0o600)
    os.close(fd)
    if os.name == "posix" and db.stat().st_mode & 0o077:
        raise ValueError("The pilot database must be private (chmod 600).")
    with closing(connect(db)):
        pass
    server = ThreadingHTTPServer(("127.0.0.1",port),Handler)
    server.host = f"127.0.0.1:{server.server_port}"
    server.settings = settings
    server.credential = ("dispatch:" + password).encode()
    server.csrf = secrets.token_hex(32)
    server.db = db
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,required=True,help="Private model and pilot windows JSON")
    parser.add_argument("--state",type=Path,default=Path.home()/".abr-pilot")
    parser.add_argument("--port",type=int,default=8765)
    args = parser.parse_args()
    config = validate_settings(json.loads(args.config.read_text(encoding="utf-8")))
    password = getpass.getpass("Private pilot password (at least 16 characters): ")
    with create_server(args.port, config, args.state, password) as server:
        print(f"ABR pilot dashboard · http://{server.host}/ · sign in as dispatch",flush=True)
        server.serve_forever()
