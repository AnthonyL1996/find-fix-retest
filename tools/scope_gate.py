#!/usr/bin/env python3
"""A forward proxy that only lets agreed traffic out.

It enforces the signed scope outside the AI: hosts, ports, methods, dates, speed and a stop file.
Usage: scope_gate.py ENGAGEMENT.yaml --log gate.jsonl [--listen 127.0.0.1:8899]

Limits: inside HTTPS it sees only host and port. Tunnels (CONNECT) are allowed only to targets marked `tls: true`.
"""
import argparse
import collections
import datetime
import http.client
import http.server
import ipaddress
import json
import pathlib
import select
import socket
import socketserver
import sys
import threading
import time
import urllib.parse

import yaml

HOP = {"connection", "proxy-connection", "proxy-authorization", "keep-alive", "te", "trailer", "upgrade", "host",
       "transfer-encoding"}


MAX_BODY = 10 * 1024 * 1024


class Refused(Exception):
    pass


class Scope:
    """The agreed scope. A missing or odd setting is an error, never a default."""

    def __init__(self, path):
        data = yaml.safe_load(pathlib.Path(path).read_text())
        try:
            gate, permission = data["gate"], data["permission"]
            if permission["signed"] is not True:
                raise ValueError("permission.signed is not true")
            self.start, self.end = (self._time(permission[k]) for k in ("valid_from", "valid_until"))
            self.targets = {}
            for t in gate["targets"]:
                host, port = str(t["host"]).lower().rstrip("."), t["port"]
                if not host or "*" in host or "/" in host or type(port) is not int:
                    raise ValueError(f"target {t} must be one exact host and one port")
                flags = {k: v for k, v in t.items() if k not in ("host", "port")}
                if set(flags) - {"tls", "private_address"} or any(type(v) is not bool for v in flags.values()):
                    raise ValueError(f"target {t}: only tls and private_address, each true or false without quotes")
                self.targets[host, port] = flags
            self.methods = {str(m).upper() for m in gate["methods"]}
            self.per_minute = gate["requests_per_minute"]
            if type(self.per_minute) is not int or self.per_minute < 1 or not self.targets or not self.methods:
                raise ValueError("targets, methods and a positive requests_per_minute are required")
            self.stop_file = pathlib.Path(path).parent / gate["stop_file"]
        except (KeyError, TypeError, ValueError) as e:
            raise SystemExit(f"scope refused: {type(e).__name__}: {e}") from None
        self.recent, self.lock = collections.deque(), threading.Lock()

    @staticmethod
    def _time(value):
        value = value if isinstance(value, datetime.datetime) else datetime.datetime.fromisoformat(str(value))
        if value.tzinfo is None:
            raise ValueError("times need a time zone, for example 2027-01-11T09:00:00+01:00")
        return value

    def still_open(self):
        if self.stop_file.exists():
            raise Refused("stopped")
        if not self.start <= datetime.datetime.now(datetime.timezone.utc) <= self.end:
            raise Refused("outside the agreed dates")

    def allow(self, host, port, method=None, tunnel=False):
        """Return the one address to connect to, or raise Refused."""
        self.still_open()
        host = host.lower().rstrip(".")
        if (host, port) not in self.targets:
            raise Refused("not in scope")
        if tunnel != self.targets[host, port].get("tls", False):
            raise Refused("tunnels are only for targets marked tls, and those need a tunnel")
        if method is not None and method not in self.methods:
            raise Refused("method not agreed")
        with self.lock:
            now = time.monotonic()
            while self.recent and now - self.recent[0] > 60:
                self.recent.popleft()
            if len(self.recent) >= self.per_minute:
                raise Refused("too fast")
            self.recent.append(now)
        try:
            address = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)[0][4][0]
        except OSError:
            raise Refused("name does not resolve") from None
        if not ipaddress.ip_address(address).is_global and not self.targets[host, port].get("private_address"):
            raise Refused("name points to a private address")
        return address  # connect to this address, so that a second lookup cannot change it


class Gate(http.server.BaseHTTPRequestHandler):
    timeout = 60
    scope, log_path, log_lock = None, None, threading.Lock()

    def log_message(self, *args):
        pass

    def note(self, decision, host, port, path=""):
        """No query strings, headers or bodies: they can hold client data."""
        line = {"time": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "decision": decision, "method": self.command, "host": host, "port": port, "path": path}
        with self.log_lock, open(self.log_path, "a") as f:
            f.write(json.dumps(line) + "\n")

    def refuse(self, why, host="", port=0, path=""):
        self.note(f"refused: {why}", host, port, path)
        self.close_connection = True
        self.send_error(403, f"Scope gate: {why}")

    def do_CONNECT(self):
        host, _, port = self.path.rpartition(":")
        try:
            port = int(port)
            address = self.scope.allow(host, port, tunnel=True)
            far = socket.create_connection((address, port), timeout=15)
        except ValueError:
            return self.refuse("bad address")
        except Refused as e:
            return self.refuse(str(e), host, port)
        except OSError:
            return self.refuse("target does not answer", host, port)
        self.note("allowed", host, port)
        self.send_response(200, "Connected")
        self.end_headers()
        self.close_connection = True
        pair = {self.connection: far, far: self.connection}
        with far:
            while True:
                try:
                    self.scope.still_open()  # a stop also ends tunnels that are already open
                except Refused as e:
                    return self.note(f"closed: {e}", host, port)
                for ready in select.select(list(pair), [], [], 0.5)[0]:
                    try:
                        data = ready.recv(65536)
                        if not data:
                            return
                        pair[ready].sendall(data)
                    except OSError:
                        return

    def plain(self):
        url = urllib.parse.urlsplit(self.path)
        host, path = url.hostname or "", url.path or "/"
        try:
            port = url.port or 80
            lengths = self.headers.get_all("Content-Length") or ["0"]
            length = int(lengths[0]) if len(lengths) == 1 and lengths[0].strip().isdecimal() else -1
        except ValueError:
            return self.refuse("bad request")
        if url.scheme != "http" or not host or not 0 <= length <= MAX_BODY or "Transfer-Encoding" in self.headers:
            return self.refuse("bad request", host, port)
        try:
            address = self.scope.allow(host, port, self.command)
        except Refused as e:
            return self.refuse(str(e), host, port, path)
        try:
            body = self.rfile.read(length)
            self.scope.still_open()  # the body may have taken a while
        except Refused as e:
            return self.refuse(str(e), host, port, path)
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP}
        headers["Host"] = f"{host}:{port}"  # never the header the client sent: it could name another site
        far = http.client.HTTPConnection(address, port, timeout=30)
        try:
            far.request(self.command, path + (f"?{url.query}" if url.query else ""), body, headers)
            answer = far.getresponse()
        except (OSError, http.client.HTTPException, ValueError):
            far.close()
            return self.refuse("target does not answer", host, port, path)
        self.note("allowed", host, port, path)
        self.close_connection = True
        try:
            self.scope.still_open()
            self.send_response(answer.status)
            for k, v in answer.getheaders():
                if k.lower() not in HOP:
                    self.send_header(k, v)
            self.send_header("Connection", "close")
            self.end_headers()
            while data := answer.read1(65536):
                self.scope.still_open()  # a stop also cuts an answer that is under way
                self.wfile.write(data)
        except Refused as e:
            self.note(f"closed: {e}", host, port, path)
        except (OSError, http.client.HTTPException):
            self.note("closed: connection lost", host, port, path)
        finally:
            far.close()

    def __getattr__(self, name):
        """Send every method through the same checks, so that unusual ones are refused and logged too."""
        if name.startswith("do_"):
            return self.plain
        raise AttributeError(name)


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        """Without the name lookup of the standard server, which stalls the start where DNS is blocked."""
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = self.server_address[:2]


def serve(engagement, log, listen="127.0.0.1:8899"):
    host, _, port = listen.rpartition(":")
    handler = type("BoundGate", (Gate,), {"scope": Scope(engagement), "log_path": log})
    return Server((host, int(port)), handler)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("engagement")
    p.add_argument("--log", required=True)
    p.add_argument("--listen", default="127.0.0.1:8899")
    a = p.parse_args()
    gate = serve(a.engagement, a.log, a.listen)
    print(f"scope gate on {a.listen}; create the stop file to end all traffic", file=sys.stderr)
    gate.serve_forever()
