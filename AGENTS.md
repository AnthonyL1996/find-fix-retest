# Rules for agents that edit this repository

- Never add client names, findings, data, prices or signed documents. The repository is public. (human judgement)
- Never add working attack code against real products. The practice app and its replay are the only exception. (human judgement)
- Never weaken "no signed permission, no test" or the need for a person to verify. (human judgement)
- Facts about law, prices, programmes and products need a link, and a row in `sources.md`. (check: sources)
- Raise a "Last verified" date only after opening the page's sources again. (human judgement)
- Every page is reachable from the README or its folder's pages. (check: links)
- The sample report is generated. Edit the findings, then run `tools/report.py practice`. (check: report)
- Plain, short sentences for readers who are not security experts. (human judgement)
- Run `python3 scripts/check.py`, `python3 -m pytest -q` and `python3 scripts/mutate.py` before a commit.
