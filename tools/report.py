#!/usr/bin/env python3
"""Build the client report from checked findings. Refuses a finding that no person has verified.

Usage: report.py FOLDER            write FOLDER/report.md
       report.py FOLDER --check    fail if FOLDER/report.md is out of date
FOLDER holds engagement.yaml and findings/*.yaml.
"""
import argparse
import datetime
import pathlib
import re
import sys

import yaml
from cvss import CVSS4
from cvss.exceptions import CVSSError

NEED = ("id", "title", "cvss", "where", "summary", "impact", "evidence", "replay", "fix", "references", "found_by",
        "verified", "status")
STATUS = {"open": "Open", "fixed": "Fixed, retested", "accepted": "Risk accepted by the client"}
JOB_TEXT = ("title", "client", "notice", "version", "handling", "people", "scope", "method", "limits", "summary", "next_steps",
            "strengths")
PLACEHOLDER = re.compile(r"(?<![a-z])(todo|tbd|fixme|xxx)(?![a-z])|^\s*n/?a\s*$|\[…\]|\[\.\.\.\]", re.I)
ORDER = ["Critical", "High", "Medium", "Low", "None"]


class Problem(Exception):
    pass


def weak(value):
    """Empty, blank or still a placeholder, at any depth."""
    if isinstance(value, dict):
        return not value or any(weak(v) for v in value.values())
    if isinstance(value, (list, tuple)):
        return not value or any(weak(v) for v in value)
    return value is None or not str(value).strip() or bool(PLACEHOLDER.search(str(value)))


def is_date(value):
    return isinstance(value, datetime.date) and not isinstance(value, datetime.datetime)


def load(folder):
    folder = pathlib.Path(folder)
    job = yaml.safe_load((folder / "engagement.yaml").read_text())
    findings, errors, seen = [], [], set()
    testers = set(job["people"]["testers"])
    start, end, written = (job["dates"][k] for k in ("start", "end", "report"))
    errors += [f"engagement.yaml: {k} is empty or still a placeholder" for k in JOB_TEXT if weak(job.get(k))]
    if job["permission"]["signed"] is not True:
        errors.append("engagement.yaml: the permission is not signed")
    tomorrow = datetime.date.today() + datetime.timedelta(days=1)  # time zones differ
    if not (all(map(is_date, (start, end, written))) and start <= end <= written <= tomorrow):
        raise Problem("engagement.yaml: dates.start, end and report must be dates, in order and not in the future")
    first, last = (datetime.datetime.fromisoformat(str(job["permission"][k])).date() for k in ("valid_from", "valid_until"))
    if not first <= start <= end <= last:
        errors.append("engagement.yaml: the test dates fall outside the signed permission")
    for path in sorted((folder / "findings").iterdir()):
        if path.suffix != ".yaml" or not path.is_file():
            errors.append(f"{path.name}: unexpected file; findings end in .yaml")
            continue
        f = yaml.safe_load(path.read_text())
        missing = [k for k in NEED if weak(f.get(k))]
        if missing:
            errors.append(f"{path.name}: missing {', '.join(missing)}")
            continue
        if f["id"] in seen:
            errors.append(f"{path.name}: {f['id']} is used twice")
        seen.add(f["id"])
        v = f["verified"]
        if not isinstance(v, dict) or v.get("by") not in testers:
            errors.append(f"{path.name}: verified needs a tester named in engagement.yaml")
            continue
        if not is_date(v.get("on")) or not start <= v["on"] <= written:
            errors.append(f"{path.name}: verified needs a date between the start and the report")
            continue
        if f["where"]["target"] not in job["scope"]["in"]:
            errors.append(f"{path.name}: {f['where']['target']} is not in scope")
        if f["status"] not in STATUS:
            errors.append(f"{path.name}: status must be one of {', '.join(STATUS)}")
        retest = f.get("retest") or {}
        if f["status"] == "fixed" and not (retest.get("by") in testers and is_date(retest.get("on"))
                                           and v["on"] <= retest["on"] <= written
                                           and retest.get("passed") is True and not weak(retest.get("result"))):
            errors.append(f"{path.name}: a fixed finding needs a retest: tester, date, passed: true and a result")
        accepted = f.get("accepted") or {}
        if f["status"] == "accepted" and (weak(accepted.get("by")) or accepted["by"] in testers
                                           or not is_date(accepted.get("on")) or not v["on"] <= accepted["on"] <= written):
            errors.append(f"{path.name}: an accepted risk needs the client's name and a date")
        try:
            score = CVSS4(f["cvss"])
            f["score"], f["severity"] = float(score.base_score), score.severity
        except CVSSError as e:
            errors.append(f"{path.name}: {e}")
            continue
        findings.append(f)
    if errors:
        raise Problem("\n".join(errors))
    return job, sorted(findings, key=lambda f: (-f["score"], f["id"]))


def bullets(items):
    return "\n".join(f"- {i}" for i in items)


def render(job, findings):
    count = {s: sum(f["severity"] == s for f in findings) for s in ORDER}
    left = [f for f in findings if f["status"] != "fixed"]
    out = [f"# {job['title']}", "", job["notice"].strip(), "",
           "| | |", "|---|---|", f"| Client | {job['client']} |", f"| Tested by | {', '.join(job['people']['testers'])} |",
           f"| Test dates | {job['dates']['start']} to {job['dates']['end']} |", f"| Report version | {job['version']} |",
           f"| Handling | {job['handling']} |", "", "## Summary for management", "", job["summary"].strip(), "",
           f"We reported {len(findings)} findings. {len(findings) - len(left)} are repaired and passed a retest; "
           f"{len(left)} are open or accepted.", "",
           "| Severity | Found | Still open |", "|---|---|---|"]
    out += [f"| {s} | {count[s]} | {sum(f['severity'] == s for f in left)} |" for s in ORDER if s != "None" or count[s]]
    out += ["", "**What to do first**", "", bullets(job["next_steps"]), "", "## What was tested", "", "In scope:", "",
            bullets(job["scope"]["in"]), "", "Not in scope:", "", bullets(job["scope"]["out"]), "", "How it was tested:", "",
            bullets(job["method"]), "", "Limits of this test:", "", bullets(job["limits"]), "", "## Findings", "",
            "| ID | Finding | Severity | Status |", "|---|---|---|---|"]
    out += [f"| {f['id']} | {f['title']} | {f['severity']} ({f['score']}) | {STATUS[f['status']]} |" for f in findings]
    for f in findings:
        out += ["", f"### {f['id']}: {f['title']}", "",
                f"**{f['severity']}, {f['score']}** (CVSS-B 4.0) · {STATUS[f['status']]} · {f['where']['target']}, "
                f"`{f['where']['place']}`", "", f["summary"].strip(), "", f"**Impact.** {f['impact'].strip()}", "",
                "**Evidence**", "", "````text", f["evidence"].strip(), "````", "", f"**Repeat it.** `{f['replay']}`", "",
                f"**Fix.** {f['fix'].strip()}", ""]
        if f["status"] == "fixed":
            out += [f"**Retest.** {f['retest']['result'].strip()} ({f['retest']['by']}, {f['retest']['on']})", ""]
        if f["status"] == "accepted":
            out += [f"**Accepted by** {f['accepted']['by']}, {f['accepted']['on']}.", ""]
        out += [f"Found by: {f['found_by']}. Verified by: {f['verified']['by']}, {f['verified']['on']}. "
                f"Vector: `{f['cvss']}`", "", "References: " + ", ".join(f"[{n}]({u})" for n, u in f["references"].items())]
    out += ["", "## What went well", "", bullets(job["strengths"]), "", "## About the scores", "",
            "Scores are CVSS 4.0 base scores. They measure technical severity, not the risk to your business. "
            "We ranked the next steps with your situation in mind.", ""]
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", type=pathlib.Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    try:
        text = render(*load(a.folder))
    except Problem as e:
        sys.exit(f"report refused:\n{e}")
    target = a.folder / "report.md"
    if a.check:
        if not target.exists() or target.read_text() != text:
            sys.exit(f"{target} is out of date: run tools/report.py {a.folder}")
        return
    target.write_text(text)
    print(f"wrote {target}")


if __name__ == "__main__":
    main()
