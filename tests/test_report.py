import datetime
import pathlib
import shutil
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import report  # noqa: E402


SAM, DAY = "Sam Sample (made up)", datetime.date(2026, 12, 28)


@pytest.fixture
def job(tmp_path):
    shutil.copytree(ROOT / "practice", tmp_path / "job")

    def change(**values):
        path = tmp_path / "job/findings/F-01.yaml"
        path.write_text(yaml.safe_dump({**yaml.safe_load(path.read_text()), **values}))
        return report.load(tmp_path / "job")
    return change


def test_sample_report_is_current():
    assert (ROOT / "practice/report.md").read_text() == report.render(*report.load(ROOT / "practice"))


@pytest.mark.parametrize("bad, why", [
    ({"verified": None}, "missing verified"), ({"verified": {"by": "an AI agent", "on": datetime.date(2026, 12, 28)}}, "tester named"),
    ({"evidence": ""}, "missing evidence"), ({"replay": ""}, "missing replay"), ({"id": "F-02"}, "used twice"),
    ({"where": {"target": "Another site", "place": "/"}}, "not in scope"), ({"cvss": "high"}, "F-01"),
    ({"evidence": "  "}, "missing evidence"), ({"evidence": "TODO"}, "missing evidence"),
    ({"verified": {"by": SAM, "on": datetime.date(2020, 1, 1)}}, "between the start"),
    ({"verified": {"by": SAM, "on": datetime.date(2031, 1, 1)}}, "between the start"),
    ({"verified": {"by": SAM, "on": "2026-12-28"}}, "between the start"),
    ({"retest": {"by": SAM, "on": DAY, "passed": False, "result": "Still there"}}, "needs a retest"),
    ({"retest": {"by": "an AI agent", "on": DAY, "passed": True, "result": "Gone"}}, "needs a retest"),
    ({"status": "accepted"}, "accepted risk needs"), ({"evidence": "N/A"}, "missing evidence"),
    ({"fix": "TODO_LATER"}, "missing fix"), ({"found_by": []}, "missing found_by"),
    ({"status": "accepted", "accepted": {"by": "Client director"}}, "accepted risk needs"),
    ({"status": "accepted", "accepted": {"by": SAM, "on": DAY}}, "accepted risk needs"),
    ({"status": "accepted", "accepted": {"by": "Client director", "on": datetime.date(2099, 1, 1)}}, "accepted risk needs"),
    ({"retest": {"by": SAM, "on": datetime.date(2026, 12, 27), "passed": True, "result": "Gone"}}, "needs a retest"), ({"retest": None}, "needs a retest"), ({"status": "probably fine"}, "status must be")])
def test_weak_findings_are_refused(job, bad, why):
    with pytest.raises(report.Problem, match=why):
        job(**bad)


def test_no_finding_disappears(job, tmp_path):
    (tmp_path / "job/findings/F-01.yaml").rename(tmp_path / "job/findings/F-01.yml")
    with pytest.raises(report.Problem, match="unexpected file"):
        report.load(tmp_path / "job")


def test_unsigned_permission_gives_no_report(job, tmp_path):
    path = tmp_path / "job/engagement.yaml"
    path.write_text(path.read_text().replace("signed: true", "signed: false"))
    with pytest.raises(report.Problem, match="not signed"):
        report.load(tmp_path / "job")


@pytest.mark.parametrize("path, value, why", [
    (["client"], "[…]", "client is empty"), (["summary"], "TODO", "summary is empty"), (["limits"], [], "limits is empty"),
    (["dates", "end"], datetime.date(2020, 1, 1), "in order"), (["dates", "report"], datetime.date(2099, 1, 1), "future"),
    (["permission", "valid_until"], "2026-01-01T00:00:00+01:00", "outside the signed permission")])
def test_weak_job_details_are_refused(job, tmp_path, path, value, why):
    file = tmp_path / "job/engagement.yaml"
    data = yaml.safe_load(file.read_text())
    spot = data
    for key in path[:-1]:
        spot = spot[key]
    spot[path[-1]] = value
    file.write_text(yaml.safe_dump(data))
    with pytest.raises(report.Problem, match=why):
        report.load(tmp_path / "job")


def test_accepted_risk_is_shown(job):
    text = report.render(*job(status="accepted", accepted={"by": "Client director", "on": DAY}))
    assert "**Accepted by** Client director, 2026-12-28." in text


def test_open_findings_are_counted(job):
    text = report.render(*job(status="open", retest=None))
    assert "| High | 2 | 1 |" in text and "3 are repaired and passed a retest; 1 are open" in text
