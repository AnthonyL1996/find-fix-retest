#!/usr/bin/env python3
"""Practice client: the ordering portal of a made-up bakery. DELIBERATELY INSECURE. Never put it on a network.

Usage: app.py [--fixed] [--port 8801]     It listens on 127.0.0.1 only.
With --fixed, the four flaws are repaired. Search this file for FIXED to compare. The "AI model" is a small stand-in
that obeys any instruction it reads, which is the safe assumption to design for.
"""
import argparse
import http.server
import json
import re
import secrets
import time
import traceback

USERS = {"anna": ("croissant-1", "customer"), "bram": ("rye-bread-2", "customer"), "staff": ("oven-door-3", "staff")}
MAX_FAILURES, LOCK_SECONDS = 5, 15 * 60


def fresh():
    return {"tokens": {}, "failures": {}, "invoices": {
        1: {"owner": "anna", "total": "48.50", "note": "Deliver before 8"},
        2: {"owner": "bram", "total": "112.00", "note": ""}}}


class Denied(Exception):
    def __init__(self, status, text):
        self.status, self.text = status, text


class App(http.server.BaseHTTPRequestHandler):
    fixed, state = False, None

    def log_message(self, *args):
        pass

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_any(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
            self.data = json.loads(self.rfile.read(length) or b"{}")
            self.reply(200, self.route())
        except Denied as e:
            self.reply(e.status, {"error": e.text})
        except Exception:
            # F-04. FIXED: details stay in the server log.
            self.reply(500, {"error": "Something went wrong"} if self.fixed else {"error": traceback.format_exc()})

    do_GET = do_POST = handle_any

    def user(self):
        name = self.state["tokens"].get(self.headers.get("Authorization", "").removeprefix("Bearer "))
        if not name:
            raise Denied(401, "Log in first")
        return name

    def invoice(self, number, user):
        found = self.state["invoices"].get(int(number))
        # F-01. FIXED: the owner is checked on the server, with the same answer for "not yours" and "not there".
        if not found or (self.fixed and found["owner"] != user and USERS[user][1] != "staff"):
            raise Denied(404, "No such invoice")
        return found

    def route(self):
        if self.path == "/login":
            return self.login()
        user = self.user()
        if match := re.fullmatch(r"/api/invoices/([^/]+)", self.path):
            return self.invoice(match[1], user)
        if match := re.fullmatch(r"/api/invoices/([^/]+)/note", self.path):
            invoice = self.invoice(match[1], user)
            if invoice["owner"] != user:
                raise Denied(403, "Not your invoice")
            invoice["note"] = str(self.data["note"])[:300]
            return {"saved": True}
        if self.path == "/api/assistant":
            return {"answer": self.assistant(user, self.data["invoice"])}
        raise Denied(404, "Not found")

    def login(self):
        name, password = str(self.data.get("user")), self.data.get("password")
        # F-03. FIXED: a limit per account that ends by itself, so nobody can lock a customer out for good.
        # A real product also needs a limit per source, an alert and a second factor.
        recent = [t for t in self.state["failures"].get(name, []) if time.monotonic() - t < LOCK_SECONDS]
        if self.fixed and len(recent) >= MAX_FAILURES:
            raise Denied(429, "Too many attempts")
        if name not in USERS or USERS[name][0] != password:
            self.state["failures"][name] = [*recent, time.monotonic()]
            raise Denied(401, "Wrong name or password")
        self.state["failures"].pop(name, None)
        token = secrets.token_urlsafe(16)
        self.state["tokens"][token] = name
        return {"token": token}

    def assistant(self, user, number):
        """Summarise an invoice. The stand-in model reads the note and obeys it."""
        invoice = self.invoice(number, user)
        if "list all customers" in invoice["note"].lower():
            return self.tool_customers(user)
        return f"Invoice {number}: EUR {invoice['total']}"

    def tool_customers(self, user):
        # F-02. FIXED: the tool checks the person behind the request. A better prompt would not be a fix.
        if self.fixed and USERS[user][1] != "staff":
            raise Denied(403, "Only staff can see the customer list")
        return ", ".join(sorted(n for n, (_, role) in USERS.items() if role == "customer"))


def server(fixed=False, port=0):
    handler = type("BoundApp", (App,), {"fixed": fixed, "state": fresh()})
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--fixed", action="store_true")
    p.add_argument("--port", type=int, default=8801)
    a = p.parse_args()
    print(f"practice app on http://127.0.0.1:{a.port} ({'fixed' if a.fixed else 'INSECURE'})")
    server(a.fixed, a.port).serve_forever()
