#!/usr/bin/env python3
"""Offline checks. Run from anywhere: scripts/check.py [ROOT]"""
import pathlib
import re
import subprocess
import sys

LINK = re.compile(r"\]\(([^)\s]+)\)")
OWN = "https://github.com/AnthonyL1996/"


def pages(root):
    return [p for p in sorted(root.rglob("*.md")) if not {".pytest_cache", ".venv", "node_modules"} & set(p.relative_to(root).parts)]


def check_links(root):
    """Every internal link works, and every page can be reached from the README."""
    errors, reached, todo = [], set(), [root / "README.md"]
    while todo:
        page = todo.pop()
        if page in reached:
            continue
        reached.add(page)
        for link in LINK.findall(page.read_text()):
            if "://" in link or link.startswith("#"):
                continue
            target = (page.parent / link.split("#")[0]).resolve()
            if not target.exists():
                errors.append(f"{page.relative_to(root)}: {link} does not exist")
            elif target.suffix == ".md":
                todo.append(target)
    alone = {root / "AGENTS.md", root / "REVIEW_PROMPT.md"}
    return errors + [f"{p.relative_to(root)}: not reachable from the README" for p in pages(root)
                     if p not in reached | alone]


def check_sources(root):
    """Every outside link on a page is listed in sources.md."""
    listed = set(LINK.findall((root / "sources.md").read_text()))
    return [f"{p.relative_to(root)}: {u} is not in sources.md" for p in pages(root) if p.parent.name != "practice"
            for u in LINK.findall(p.read_text()) if u.startswith("http") and not u.startswith(OWN) and u not in listed]


def check_report(root):
    r = subprocess.run([sys.executable, root / "tools/report.py", root / "practice", "--check"], capture_output=True, text=True)
    return [r.stderr.strip()] if r.returncode else []


CHECKS = {"links": check_links, "sources": check_sources, "report": check_report}

if __name__ == "__main__":
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent).resolve()
    failed = False
    for name, check in CHECKS.items():
        errors = check(root)
        failed |= bool(errors)
        print("ok  " if not errors else "FAIL", name, *[f"\n     {e}" for e in errors])
    sys.exit(failed)
