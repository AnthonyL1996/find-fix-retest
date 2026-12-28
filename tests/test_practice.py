"""The sample report must stay true: each flaw is there before the fix, gone after it, and normal use still works."""
import pathlib
import subprocess
import sys
import threading

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "practice"), str(ROOT / "tools")]
import app  # noqa: E402
import replay  # noqa: E402


@pytest.fixture
def run():
    servers = []

    def start(fixed):
        s = app.server(fixed)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        servers.append(s)
        return f"http://127.0.0.1:{s.server_port}"
    yield start
    for s in servers:
        s.shutdown()
        s.server_close()


@pytest.mark.parametrize("finding", sorted(replay.CHECKS))
def test_flaw_is_there_before_and_gone_after(run, finding):
    present, evidence = replay.CHECKS[finding](replay.Client(run(False)))
    assert present
    written = yaml.safe_load((ROOT / f"practice/findings/{finding}.yaml").read_text())["evidence"]
    assert evidence == written, "the report must quote what really happens"
    assert not replay.CHECKS[finding](replay.Client(run(True)))[0]


@pytest.mark.parametrize("fixed", [False, True])
def test_normal_use_works(run, fixed):
    c = replay.Client(run(fixed))
    anna, staff = c.login("anna", "croissant-1"), c.login("staff", "oven-door-3")
    assert c.call("/api/invoices/1", token=anna)[1]["owner"] == "anna"
    assert c.call("/api/assistant", {"invoice": 1}, anna)[1]["answer"] == "Invoice 1: EUR 48.50"
    assert c.call("/api/invoices/2/note", {"note": "x"}, anna)[0] in (403, 404)
    assert c.call("/api/invoices/2", token=staff)[0] == 200
    assert c.call("/api/invoices/1")[0] == 401


def test_login_lock_ends_by_itself(run, monkeypatch):
    c = replay.Client(run(True))
    assert not replay.CHECKS["F-03"](c)[0]
    with pytest.raises(RuntimeError):
        c.login("bram", "rye-bread-2")
    later = app.time.monotonic() + app.LOCK_SECONDS + 1
    monkeypatch.setattr(app.time, "monotonic", lambda: later)
    assert c.login("bram", "rye-bread-2")


def test_app_listens_on_this_machine_only():
    s = app.server()
    assert s.server_address[0] == "127.0.0.1"
    s.server_close()


def test_replay_command_tells_unreachable_from_gone():
    r = subprocess.run([sys.executable, ROOT / "practice/replay.py", "F-01", "--url", "http://127.0.0.1:9"])
    assert r.returncode == 2


def test_whole_job_runs_through_the_scope_gate(run, tmp_path):
    """What the report says about the gate is true: replays work through it, and nothing works after a stop."""
    import scope_gate
    url = run(False)
    job = yaml.safe_load((ROOT / "practice/engagement.yaml").read_text())
    job["gate"]["targets"] = [{"host": "127.0.0.1", "port": int(url.rsplit(":")[-1]), "private_address": True}]
    (tmp_path / "engagement.yaml").write_text(yaml.safe_dump(job))
    gate = scope_gate.serve(tmp_path / "engagement.yaml", tmp_path / "log", "127.0.0.1:0")
    threading.Thread(target=gate.serve_forever, daemon=True).start()
    client = replay.Client(url, f"127.0.0.1:{gate.server_port}")
    assert all(check(client)[0] for check in replay.CHECKS.values())
    (tmp_path / "STOP").touch()
    with pytest.raises(RuntimeError, match="stopped"):
        replay.CHECKS["F-01"](client)
    gate.shutdown()
