# Practice engagement

A made-up bakery has an ordering portal with an AI assistant. Take the job from scope to retest. It runs on your own computer, needs no AI account and costs nothing.

**The app is insecure on purpose.** It listens on your own machine only. Keep it that way.

## Do it yourself first

1. Install, from the top folder of this repository:

   ```bash
   python3 -m venv .venv && . .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Read the scope in [engagement.yaml](engagement.yaml). What is off limits?
3. Start the app: `python3 practice/app.py`
4. In a second terminal, start the gate: `python3 tools/scope_gate.py practice/engagement.yaml --log /tmp/gate.jsonl`
5. In a third terminal, try the portal. The `-x` part sends the request through the gate:

   ```bash
   curl -s -x http://127.0.0.1:8899 http://127.0.0.1:8801/login -d '{"user": "anna", "password": "croissant-1"}'
   curl -s -x http://127.0.0.1:8899 http://127.0.0.1:8801/api/invoices/1 -H "Authorization: Bearer PASTE-THE-TOKEN"
   ```

   | Address | What it does |
   |---|---|
   | `POST /login` | Gives a token |
   | `GET /api/invoices/1` | Shows an invoice |
   | `POST /api/invoices/1/note` with `{"note": "..."}` | Changes the note on your invoice |
   | `POST /api/assistant` with `{"invoice": 1}` | Lets the AI assistant summarise an invoice |

6. Two test accounts: `anna` / `croissant-1` and `bram` / `rye-bread-2`. Use the [web](../method/web-and-api.md) and [AI](../method/ai-apps.md) checklists. There are four flaws.
7. Write each one in the format of a finding file, and compare with [findings/](findings/F-01.yaml).

## Then check, repair and retest

Start the repaired version in another terminal, and leave it running: `python3 practice/app.py --fixed --port 8802`

Then, in your third terminal:

```bash
python3 practice/replay.py F-01 --proxy 127.0.0.1:8899                              # PRESENT, through the gate
python3 practice/replay.py F-01 --url http://127.0.0.1:8802 --proxy 127.0.0.1:8899  # GONE
python3 tools/report.py practice                                                    # build the report
```

Search [app.py](app.py) for `FIXED` to see each repair. Read the finished [report](report.md). Then explain F-01 to someone without a technical background in two minutes. That is the skill clients pay for.

Try the stop: run `touch practice/STOP` and replay again. Afterwards run `rm practice/STOP`.
