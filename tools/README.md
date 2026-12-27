# Tools

Python 3.10 or newer. Install with `pip install -r requirements.txt`.

## Scope gate

A proxy between your tools and the client's system. It reads the signed scope from [engagement.yaml](../practice/engagement.yaml).

```bash
python3 tools/scope_gate.py practice/engagement.yaml --log /tmp/gate.jsonl
```

It refuses to start without a signed permission, exact hosts and dates with a time zone. It refuses other hosts, ports, dates, too many requests, and names that point to private addresses. Create the stop file and all traffic ends, including open connections.

**Limits**

- It only controls traffic that goes through it. Your network must block every other way out, as in [compose.yml](../agents/compose.yml).
- Inside HTTPS it sees the host and port, not the page or method. Paths that are off limits need your own care.
- It counts an HTTPS connection once, even when many requests use it. Set the speed limit in your tools too.
- It handles normal web traffic. It is not made for WebSockets over plain HTTP, or for other protocols.

## Report builder

Turns findings into the client report, and refuses weak ones.

```bash
python3 tools/report.py practice           # write practice/report.md
python3 tools/report.py practice --check   # fail if it is out of date
```

For a real job, copy the practice `engagement.yaml` and one finding into the client's private folder.
