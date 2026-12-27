import datetime
import http.client
import http.server
import json
import pathlib
import socket
import sys
import threading

import pytest
import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import scope_gate  # noqa: E402


class Target(http.server.BaseHTTPRequestHandler):
    seen = []

    def do_GET(self):
        Target.seen.append((self.path, dict(self.headers)))
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"hi")

    do_POST = do_GET

    def log_message(self, *a):
        pass


def spin(server):
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


@pytest.fixture
def lab(tmp_path):
    target, other = (spin(http.server.ThreadingHTTPServer(("127.0.0.1", 0), Target)) for _ in range(2))
    Target.seen.clear()
    now = datetime.datetime.now(datetime.timezone.utc)
    config = {"permission": {"signed": True, "valid_from": (now - datetime.timedelta(hours=1)).isoformat(),
                             "valid_until": (now + datetime.timedelta(hours=1)).isoformat()},
              "gate": {"targets": [{"host": "127.0.0.1", "port": target.server_port, "private_address": True}],
                       "methods": ["GET"], "requests_per_minute": 50, "stop_file": "STOP"}}

    class Lab:
        port, other_port, folder = target.server_port, other.server_port, tmp_path
        log = tmp_path / "log"

        def gate(self, **change):
            for path, value in change.items():
                part, key = path.split("__")
                config[part][key] = value
            (tmp_path / "e.yaml").write_text(yaml.safe_dump(config))
            self.server = spin(scope_gate.serve(tmp_path / "e.yaml", self.log, "127.0.0.1:0"))
            return self

        def ask(self, url, method="GET", headers=None):
            c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)
            c.request(method, url, headers=headers or {})
            return c.getresponse().status

        def tunnel(self, where):
            s = socket.create_connection(("127.0.0.1", self.server.server_port), timeout=10)
            s.sendall(f"CONNECT {where} HTTP/1.1\r\n\r\n".encode())
            return s, s.recv(4096).split()[1].decode()
    return Lab()


def test_agreed_traffic_passes_and_the_log_has_no_query(lab):
    lab.gate()
    assert lab.ask(f"http://127.0.0.1:{lab.port}/a?token=secret", headers={"Host": "elsewhere.example"}) == 200
    path, headers = Target.seen[0]
    assert path == "/a?token=secret" and headers["Host"] == f"127.0.0.1:{lab.port}"
    assert "secret" not in lab.log.read_text() and json.loads(lab.log.read_text())["decision"] == "allowed"


def test_everything_else_is_refused(lab):
    lab.gate()
    assert lab.ask(f"http://127.0.0.1:{lab.other_port}/") == 403
    assert lab.ask(f"http://localhost:{lab.port}/") == 403
    assert lab.ask(f"http://127.0.0.1:{lab.port}/", "POST") == 403
    assert lab.ask("/no-host") == 403
    assert lab.ask(f"http://127.0.0.1:{lab.port}/", headers={"Transfer-Encoding": "chunked"}) == 403
    assert lab.tunnel(f"127.0.0.1:{lab.other_port}")[1] == "403"
    assert not Target.seen


def test_dates(lab):
    past = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=1)
    assert lab.gate(permission__valid_until=past.isoformat()).ask(f"http://127.0.0.1:{lab.port}/") == 403


def test_speed(lab):
    lab.gate(gate__requests_per_minute=3)
    assert [lab.ask(f"http://127.0.0.1:{lab.port}/") for _ in range(5)] == [200] * 3 + [403] * 2


def test_private_addresses_need_a_clear_yes(lab):
    lab.gate(gate__targets=[{"host": "127.0.0.1", "port": lab.port}])
    assert lab.ask(f"http://127.0.0.1:{lab.port}/") == 403


def test_stop_file_ends_new_and_open_traffic(lab):
    quiet = socket.create_server(("127.0.0.1", 0))  # a server that never closes: only the gate can end this
    port = quiet.getsockname()[1]
    lab.gate(gate__targets=[{"host": "127.0.0.1", "port": port, "private_address": True}])
    s, status = lab.tunnel(f"127.0.0.1:{port}")
    far, _ = quiet.accept()
    assert status == "200"
    s.sendall(b"ping")
    assert far.recv(10) == b"ping"
    (lab.folder / "STOP").touch()
    s.settimeout(5)
    assert s.recv(10) == b"", "the open tunnel must end"
    assert lab.tunnel(f"127.0.0.1:{port}")[1] == "403"


@pytest.mark.parametrize("change", [
    {"permission__signed": False}, {"permission__signed": "yes"}, {"permission__valid_until": "2027-01-01T00:00:00"},
    {"gate__targets": []}, {"gate__targets": [{"host": "*.example.com", "port": 443}]},
    {"gate__targets": [{"host": "10.0.0.0/8", "port": 443}]}, {"gate__targets": [{"host": "example.com"}]},
    {"gate__requests_per_minute": 0}, {"gate__methods": []}])
def test_unclear_scope_does_not_start(lab, change):
    with pytest.raises(SystemExit, match="scope refused"):
        lab.gate(**change)
