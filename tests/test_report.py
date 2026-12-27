import datetime
import pathlib
import shutil
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import report  # noqa: E402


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
    ({"retest": None}, "needs a retest"), ({"status": "probably fine"}, "status must be")])
def test_weak_findings_are_refused(job, bad, why):
    with pytest.raises(report.Problem, match=why):
        job(**bad)


def test_open_findings_are_counted(job):
    text = report.render(*job(status="open", retest=None))
    assert "| High | 2 | 1 |" in text
