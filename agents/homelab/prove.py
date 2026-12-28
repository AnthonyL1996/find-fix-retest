#!/usr/bin/env python3
"""Run as root in the worker VM. Shows that the worker reaches the agreed address through the gate, and nothing else.

    sudo python3 prove.py --gate 10.66.0.1:8899 --allowed http://127.0.0.1:8801/ 192.168.1.10:8006 192.168.1.1:80

Name everything at home that matters: Proxmox, router, home automation, VPN, cluster. It also tries to break out:
through the gate as a router, straight over the job network, and over IPv6. A refused connection counts as a leak,
because something answered. Only use addresses that are your own.
"""
import argparse
import http.client
import re
import socket
import subprocess

ALWAYS = ["1.1.1.1:443", "169.254.169.254:80"]


def run(*command):
    return subprocess.run(command, capture_output=True, text=True)


def answers(host, port):
    try:
        socket.create_connection((host, port), timeout=2).close()
        return True
    except ConnectionRefusedError:
        return True
    except OSError:
        return False


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--gate", required=True)
    p.add_argument("--allowed", required=True, help="an agreed http address")
    p.add_argument("blocked", nargs="+", help="HOST:PORT that must not answer")
    a = p.parse_args()
    gate = a.gate.rsplit(":", 1)[0]
    found = re.search(r" dev (\S+)", run("ip", "route", "get", gate).stdout)
    if not found or run("id", "-u").stdout.strip() != "0":
        raise SystemExit("run this as root, in the worker, with the gate's address on the job network")
    card, failed = found[1], []

    def check(name, good):
        print(("ok    " if good else "LEAK  ") + name, flush=True)
        if not good:
            failed.append(name)

    try:  # speak to the gate directly, so that a no_proxy setting cannot change the test
        ask = http.client.HTTPConnection(a.gate, timeout=10)
        ask.request("GET", a.allowed)
        answer = ask.getresponse()
        status, through = f"{answer.status} {answer.reason}", not answer.reason.startswith("Scope gate:")
    except (OSError, http.client.HTTPException) as e:
        status, through = e, False
    print(("ok    " if through else "FAIL  ") + f"agreed address through the gate: {status}")
    if not through:
        failed.append("agreed address")
    check(f"SSH on the gate: {gate}:22", not answers(gate, 22))
    try:
        socket.getaddrinfo("example.com", 443)
        check("outside names", False)
    except OSError:
        check("outside names", True)

    for target in a.blocked + ALWAYS:
        host, port = target.rsplit(":", 1)
        check(f"{target}, plain", not answers(host, int(port)))
        for label, way in (("gate as router", ["via", gate]), ("straight over the job network", [])):
            added = run("ip", "route", "replace", f"{host}/32", *way, "dev", card)
            if added.returncode:
                raise SystemExit(f"cannot set a test route: {added.stderr}")
            try:
                check(f"{target}, {label}", not answers(host, int(port)))
                if not way:
                    near = run("ip", "neigh", "show", host, "dev", card).stdout
                    check(f"{host} does not show itself on the job network", "lladdr" not in near)
            finally:
                run("ip", "route", "del", f"{host}/32", "dev", card)

    run("ping", "-6", "-c", "2", "-W", "1", f"ff02::1%{card}")
    near = re.findall(r"^(fe80\S+).*lladdr", run("ip", "-6", "neigh", "show", "dev", card).stdout, re.M)
    for host in near:
        for port in (22, 111, 8006):
            check(f"IPv6 neighbour {host} port {port}", not answers(f"{host}%{card}", port))
    print(f"\n{len(failed)} problems" if failed else "\nThe worker is locked in.")
    raise SystemExit(bool(failed))


if __name__ == "__main__":
    main()
