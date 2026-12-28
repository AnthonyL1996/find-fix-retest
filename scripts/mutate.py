#!/usr/bin/env python3
"""Break the repository on purpose, one way at a time. Every break must be caught."""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
GATE, REPORT, APP = "tools/scope_gate.py", "tools/report.py", "practice/app.py"
K8S = "agents/k8s/job.yaml"
CHECK, TESTS = ["scripts/check.py"], ["-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"]
BREAKS = [
    ("dead link", "README.md", "learn/path.md", "learn/gone.md", CHECK),
    ("unlisted source", "learn/path.md", "https://owasp.org/projects/crapi", "https://example.org/x", CHECK),
    ("old sample report", "practice/findings/F-01.yaml", "Check the owner", "Maybe check the owner", CHECK),
    ("gate ignores the host", GATE, "if (host, port) not in self.targets:", "if False:", TESTS),
    ("gate ignores the method", GATE, "if method is not None and method not in self.methods:", "if False:", TESTS),
    ("gate ignores the dates", GATE, "if not self.start <= datetime.datetime.now(datetime.timezone.utc) <= self.end:", "if False:", TESTS),
    ("gate ignores the stop file", GATE, "if self.stop_file.exists():", "if False:", TESTS),
    ("open tunnels survive a stop", GATE, "self.scope.still_open()  # a stop also ends", "pass  # a stop also ends", TESTS),
    ("gate has no speed limit", GATE, "if len(self.recent) >= self.per_minute:", "if False:", TESTS),
    ("gate allows private addresses", GATE, "if not ipaddress.ip_address(address).is_global and", "if False and", TESTS),
    ("gate forwards the client's Host", GATE, 'headers["Host"] = f"{host}:{port}"', 'headers["Host"] = self.headers["Host"]', TESTS),
    ("gate logs query strings", GATE, '"port": port, "path": path}', '"port": port, "path": self.path}', TESTS),
    ("gate starts unsigned", GATE, 'if permission["signed"] is not True:', "if False:", TESTS),
    ("answers continue after a stop", GATE, "self.scope.still_open()  # a stop also cuts", "pass  # a stop also cuts", TESTS),
    ("late bodies pass after a stop", GATE, "self.scope.still_open()  # the body", "pass  # the body", TESTS),
    ("tunnels to plain targets", GATE, 'if tunnel != self.targets[host, port].get("tls", False):', "if False:", TESTS),
    ("quoted false counts as yes", GATE, "any(type(v) is not bool for v in flags.values())", "False", TESTS),
    ("gate ignores the start date", GATE, "if not self.start <= datetime", "if not datetime", TESTS),
    ("gate looks the name up again", GATE, "http.client.HTTPConnection(address, port", "http.client.HTTPConnection(host, port", TESTS),
    ("speed limit never ends", GATE, "now - self.recent[0] > 60", "False", TESTS),
    ("refusals are not logged", GATE, 'self.note(f"refused: {why}", host, port, path)', "pass", TESTS),
    ("tunnels are not logged", GATE, 'self.note("allowed", host, port)', "pass", TESTS),
    ("report skips odd files", REPORT, 'errors.append(f"{path.name}: unexpected file; findings end in .yaml")', "pass", TESTS),
    ("report accepts placeholders", REPORT, 'or bool(PLACEHOLDER.search(str(value)))', "", TESTS),
    ("report accepts any date", REPORT, 'or not start <= v["on"] <= written:', "or False:", TESTS),
    ("report accepts a failed retest", REPORT, 'retest.get("passed") is True', "True", TESTS),
    ("report accepts any retester", REPORT, 'retest.get("by") in testers', "True", TESTS),
    ("report without permission", REPORT, 'if job["permission"]["signed"] is not True:', "if False:", TESTS),
    ("practice app on every network", APP, '(("127.0.0.1", port), handler)', '(("0.0.0.0", port), handler)', TESTS),
    ("login lock never ends", APP, "if time.monotonic() - t < LOCK_SECONDS", "if True", TESTS),
    ("worker may use DNS or the internet", K8S, "  podSelector: {matchLabels: {app: worker}}", "  podSelector: {matchLabels: {app: other}}", TESTS),
    ("no default deny", K8S, "policyTypes: [Ingress, Egress]\n---\napiVersion: networking.k8s.io/v1\nkind: NetworkPolicy\nmetadata: {name: worker", "policyTypes: [Ingress]\n---\napiVersion: networking.k8s.io/v1\nkind: NetworkPolicy\nmetadata: {name: worker", TESTS),
    ("worker gets a cluster token", K8S, "  automountServiceAccountToken: false\n  restartPolicy", "  restartPolicy", TESTS),
    ("gate reaches the cloud metadata address", K8S, "169.254.0.0/16, ", "", TESTS),
    ("two body lengths", GATE, "len(lengths) == 1 and", "", TESTS),
    ("no body limit", GATE, "not 0 <= length <= MAX_BODY", "length < 0", TESTS),
    ("negative body length", GATE, "not 0 <= length <= MAX_BODY", "length > MAX_BODY", TESTS),
    ("other schemes pass", GATE, 'url.scheme != "http" or ', "", TESTS),
    ("port as text accepted", GATE, "or type(port) is not int:", ":", TESTS),
    ("report from the future", REPORT, "written <= tomorrow", "written", TESTS),
    ("retest before the finding", REPORT, 'v["on"] <= retest["on"] <= written', 'retest["on"] <= written', TESTS),
    ("accepted without a date", REPORT, 'or not is_date(accepted.get("on")) or not v["on"] <= accepted["on"] <= written', "", TESTS),
    ("tester accepts the risk", REPORT, 'or accepted["by"] in testers', "", TESTS),
    ("empty lists accepted", REPORT, "return not value or any(weak(v) for v in value)\n", "return False\n", TESTS),
    ("test outside the permission", REPORT, "if not first <= start <= end <= last:", "if False:", TESTS),
    ("job placeholders accepted", REPORT, "for k in JOB_TEXT if weak(job.get(k))", "for k in ()", TESTS),
    ("report accepts any tester", REPORT, 'v.get("by") not in testers:', "False:", TESTS),
    ("report accepts out of scope", REPORT, 'if f["where"]["target"] not in job["scope"]["in"]:', "if False:", TESTS),
    ("report accepts fixed without retest", REPORT, 'if f["status"] == "fixed" and not', "if False and not", TESTS),
    ("repair F-01 undone", APP, 'if not found or (self.fixed and', "if not found or (False and", TESTS),
    ("repair F-02 undone", APP, 'if self.fixed and USERS[user][1] != "staff":', "if False:", TESTS),
    ("repair F-03 undone", APP, "if self.fixed and len(recent)", "if False and len(recent)", TESTS),
    ("repair F-04 undone", APP, "if self.fixed else {", "if False else {", TESTS),
]


def main():
    missed = 0
    for name, file, old, new, command in BREAKS:
        with tempfile.TemporaryDirectory() as tmp:
            copy = pathlib.Path(tmp) / "r"
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache"))
            text = (copy / file).read_text()
            assert text.count(old) == 1, f"{name}: the text to change is there {text.count(old)} times"
            (copy / file).write_text(text.replace(old, new))
            caught = subprocess.run([sys.executable, *command], cwd=copy, capture_output=True).returncode == 1
            missed += not caught
            print("caught" if caught else "MISSED", name)
    print(f"{len(BREAKS) - missed} of {len(BREAKS)} breaks caught")
    return bool(missed)


if __name__ == "__main__":
    sys.exit(main())
