#!/usr/bin/env bash
# Builds the homelab network with Linux network namespaces and runs prove.py in it. Needs root.
# It stands in for Proxmox: same bridge settings, same gate firewall, real scope gate. No VMs, no Proxmox firewall.
#   sudo tests/lab.sh          must pass
#   sudo tests/lab.sh weak     bridge without the two extra settings: must find a leak
#   sudo tests/lab.sh open     gate without its firewall, and routing: must find a leak
set -euo pipefail
cd "$(dirname "$0")/.."
work=$(mktemp -d); pids=()
clean() { kill "${pids[@]}" 2>/dev/null || true; for n in pve gate worker; do ip netns del "lab-$n" 2>/dev/null || true; done; rm -rf "$work"; }
trap clean EXIT
six=$(ls /proc/net/if_inet6 2>/dev/null || true); all=::
[ -n "$six" ] || { all=0.0.0.0; echo "skip  this machine has no IPv6, so that part is not tested"; }
for n in pve gate worker; do ip netns add "lab-$n"; ip -n "lab-$n" link set lo up; done
P="ip netns exec lab-pve"; G="ip netns exec lab-gate"; W="ip netns exec lab-worker"
ip -n lab-pve link add vmbr0 type bridge; ip -n lab-pve link add vmbr1 type bridge
if [ "${1:-}" != weak ]; then
  $P sysctl -qw net.ipv4.conf.vmbr1.arp_ignore=1
  [ -z "$six" ] || $P sysctl -qw net.ipv6.conf.vmbr1.disable_ipv6=1
fi
wire() { # namespace, card, bridge
  ip link add "$2" netns "lab-$1" type veth peer name "$1-$2" netns lab-pve
  ip -n lab-pve link set "$1-$2" master "$3" up; ip -n "lab-$1" link set "$2" up
}
wire gate eth0 vmbr0; wire gate eth1 vmbr1; wire worker eth0 vmbr1
ip -n lab-pve link set vmbr0 up; ip -n lab-pve link set vmbr1 up
ip -n lab-pve addr add 192.168.1.10/24 dev vmbr0
ip -n lab-gate addr add 192.168.1.50/24 dev eth0; ip -n lab-gate addr add 10.66.0.1/24 dev eth1
ip -n lab-gate route add default via 192.168.1.10
ip -n lab-worker addr add 10.66.0.2/24 dev eth0
$G nft -f agents/homelab/nftables.conf; $G sysctl -qw net.ipv4.ip_forward=0 net.ipv4.conf.all.arp_ignore=1
[ "${1:-}" != open ] || { $G nft flush ruleset; $G sysctl -qw net.ipv4.ip_forward=1; }
cp practice/engagement.yaml "$work/"
$P python3 -m http.server 8006 --bind "$all" >/dev/null 2>&1 & pids+=($!)
$G python3 practice/app.py >/dev/null 2>&1 & pids+=($!)
$G python3 tools/scope_gate.py "$work/engagement.yaml" --log "$work/gate.jsonl" --listen 10.66.0.1:8899 & pids+=($!)
sleep 3
$G python3 -c "import socket; socket.create_connection(('192.168.1.10', 8006), 3)" # the host does answer the gate
$W python3 agents/homelab/prove.py --gate 10.66.0.1:8899 --allowed http://127.0.0.1:8801/ 192.168.1.10:8006 192.168.1.50:22
touch "$work/STOP"
code=$($W curl -s --noproxy '' -o /dev/null -w '%{http_code}' -x http://10.66.0.1:8899 http://127.0.0.1:8801/)
[ "$code" = 403 ] || { echo "LEAK  after STOP: $code"; exit 1; }
echo "ok    after STOP: refused"
