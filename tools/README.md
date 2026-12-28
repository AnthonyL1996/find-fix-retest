# Tools

Python 3.10 or newer. Install with `pip install -r requirements.txt`.

## Scope gate

A proxy between your tools and the client's system. It reads the signed scope from [engagement.yaml](../practice/engagement.yaml).

```bash
python3 tools/scope_gate.py practice/engagement.yaml --log /tmp/gate.jsonl
```

It refuses to start without a signed permission, exact hosts and dates with a time zone. It refuses other hosts, ports, dates, too many requests, and names that point to private addresses. Targets that use HTTPS need `tls: true`; tunnels to other targets are refused.

The stop file sits beside `engagement.yaml`. Create it and no new request leaves. Open connections and answers under way are cut within about a second of the next data.

**Limits**

- It only controls traffic that goes through it. Your network must block every other way out, as in [compose.yml](../agents/compose.yml).
- A request that already reached the target cannot be called back.
- Inside HTTPS it sees the host and port, not the page or method. Paths that are off limits need your own care.
- It does not check which site is asked for inside the tunnel. On a shared address, such as a CDN or load balancer, a tool could reach another customer behind the same address. Fix the host name in every tool, and check the log of the tool itself.
- It counts an HTTPS connection once, even when many requests use it. Set the speed limit in your tools too.
- It handles normal web traffic. It is not made for WebSockets over plain HTTP, or for other protocols.

## Report builder

Turns findings into the client report. It refuses blank or placeholder text, unknown testers, impossible dates, a "fixed" without a passed retest, an accepted risk without a name, and stray files. It cannot judge whether the text is true. That is your work.

```bash
python3 tools/report.py practice           # write practice/report.md
python3 tools/report.py practice --check   # fail if it is out of date
```

For a real job, copy the practice `engagement.yaml` and one finding into the client's private folder.
