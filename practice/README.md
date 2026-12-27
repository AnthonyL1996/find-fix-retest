# Practice engagement

A made-up bakery has an ordering portal with an AI assistant. Take the job from scope to retest. It runs on your own computer, needs no AI account and costs nothing.

**The app is insecure on purpose.** It listens on your own machine only. Keep it that way.

## Do it yourself first

1. Install: `pip install -r requirements.txt`
2. Read the scope in [engagement.yaml](engagement.yaml). What is off limits?
3. Start the app: `python3 practice/app.py`
4. In a second terminal, start the gate: `python3 tools/scope_gate.py practice/engagement.yaml --log /tmp/gate.jsonl`
5. Two test accounts: `anna` / `croissant-1` and `bram` / `rye-bread-2`. Use the [web](../method/web-and-api.md) and [AI](../method/ai-apps.md) checklists. There are four flaws.
6. Write each one in the format of a finding file, and compare with [findings/](findings/F-01.yaml).

## Then check, repair and retest

```bash
python3 practice/replay.py F-01 --proxy 127.0.0.1:8899                              # PRESENT, through the gate
python3 practice/app.py --fixed --port 8802                                         # the repaired version
python3 practice/replay.py F-01 --url http://127.0.0.1:8802 --proxy 127.0.0.1:8899  # GONE
python3 tools/report.py practice                                                    # build the report
```

Search [app.py](app.py) for `FIXED` to see each repair. Read the finished [report](report.md). Then explain F-01 to someone without a technical background in two minutes. That is the skill clients pay for.

Try the stop: create a file named `STOP` in this folder and replay again. Delete it afterwards.
