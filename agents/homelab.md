# Your first job lab on an existing Proxmox server

Last verified: 2026-12-28

For a server that already runs your home: VPN, home automation, a small cluster. You add one closed network and two VMs. Nothing existing has to change.

CI builds this network with Linux namespaces and tries to [break out](../tests/lab.sh). The Proxmox commands themselves come from the documentation and have not been run by us. Read each one before you run it.

```mermaid
flowchart LR
    You([Your laptop: AI agent and its key]) -->|SSH| Gate
    subgraph Proxmox
      subgraph vmbr1[vmbr1: closed job network]
        Worker[Worker VM 10.66.0.2] -->|port 8899 only| Gate[Gate VM 10.66.0.1]
      end
      Home[Existing VMs: VPN, home automation, k3s]
    end
    Gate -->|agreed only| Target[(Client test system)]
```

**Leave your existing cluster out of client work.** It shares a network with your home and runs your own things. Use it to practise the [Kubernetes review](../method/self-hosted.md) on yourself.

The examples use home network `192.168.1.x`, Proxmox on `.10`, the laptop on `.20`, the gate on `.50`, and storage `local-lvm`. Change them to yours. Check that `10.66.0.x` is not already used, for example by your VPN.

## 1. Update Proxmox first

- [ ] **Be at home.** If your VPN runs in a VM on this server, it goes down during the update and locks you out.
- [ ] Back up every VM to another device, and restore one as a test.
- [ ] Coming from version 8: follow the [official guide](https://pve.proxmox.com/wiki/Upgrade_from_8_to_9), and run `pve8to9 --full` before and after.
- [ ] Network cards can get a new name after the update. Have a screen and keyboard ready.
- [ ] Turn on a second factor for your Proxmox login.

## 2. The closed network

Add this to `/etc/network/interfaces` on Proxmox, then run `ifreload -a`:

```
auto vmbr1
iface vmbr1 inet manual
    bridge-ports none
    bridge-stp off
    bridge-fd 0
    post-up sysctl -qw net.ipv6.conf.vmbr1.disable_ipv6=1
    post-up sysctl -qw net.ipv4.conf.vmbr1.arp_ignore=1
```

Keep the last two lines. Without them, the worker can see the Proxmox server itself over this "empty" network. Our test shows it.

## 3. One template

On the Proxmox server. `laptop.pub` is the public SSH key of your laptop.

```bash
wget https://cloud.debian.org/images/cloud/trixie/latest/debian-13-genericcloud-amd64.qcow2
qm create 9000 --name job-template --memory 2048 --cores 2 --cpu host --ostype l26 \
  --scsihw virtio-scsi-single --net0 virtio,bridge=vmbr0 --serial0 socket --vga serial0
qm set 9000 --scsi0 local-lvm:0,import-from=$PWD/debian-13-genericcloud-amd64.qcow2 --boot order=scsi0
qm set 9000 --ide2 local-lvm:cloudinit --ciuser job --sshkeys laptop.pub --ipconfig0 ip=dhcp
qm disk resize 9000 scsi0 20G
qm start 9000
```

Log in as `job`, install your test tools, and end with:

```bash
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y python3-yaml nftables curl git iputils-ping
sudo cloud-init clean --logs --machine-id && sudo poweroff
```

Then, on Proxmox: `qm template 9000`.

## 4. Two VMs for the job

```bash
qm clone 9000 201 --name job1-gate
qm set 201 --net0 virtio,bridge=vmbr0,firewall=1 --net1 virtio,bridge=vmbr1 \
  --ipconfig0 ip=192.168.1.50/24,gw=192.168.1.1 --ipconfig1 ip=10.66.0.1/24
qm clone 9000 202 --name job1-worker
qm set 202 --memory 4096 --net0 virtio,bridge=vmbr1 --ipconfig0 ip=10.66.0.2/24
qm start 201; qm start 202
```

The worker has one network card, on `vmbr1`. It gets no gateway.

## 5. Set up the gate

Copy [the homelab files](homelab/nftables.conf), the scope gate and `engagement.yaml` to the gate VM. Set your laptop's address in `nftables.conf` first, or you lock yourself out. The files are [the firewall](homelab/nftables.conf), [the network settings](homelab/99-job-gate.conf) and [the service](homelab/scope-gate.service).

```bash
sudo mkdir -p /opt/job && sudo cp scope_gate.py engagement.yaml /opt/job/
sudo cp nftables.conf /etc/nftables.conf
sudo cp 99-job-gate.conf /etc/sysctl.d/ && sudo sysctl --system
sudo cp scope-gate.service /etc/systemd/system/ && sudo systemctl daemon-reload
sudo systemctl enable --now nftables scope-gate
systemctl status scope-gate
```

**Second lock, in Proxmox.** This keeps the gate away from your home even if the gate itself is broken into. Save as `/etc/pve/firewall/201.fw`:

```
[OPTIONS]
enable: 1
policy_in: DROP
policy_out: DROP

[RULES]
IN ACCEPT -source 192.168.1.20 -p tcp -dport 22
OUT ACCEPT -dest 192.168.1.1 -p udp -dport 53
OUT ACCEPT -dest CLIENT-ADDRESS -p tcp -dport 443
```

It works only when the firewall is also on for the whole datacenter. **That switch [blocks traffic to the Proxmox server](https://pve.proxmox.com/pve-docs/chapter-pve-firewall.html) by default.** First put your laptop in an IP set named `management`, keep an SSH session open, then switch it on and check that you can still log in. Services that the server itself offers, such as file sharing, need their own rule.

## 6. Work from your laptop

In `~/.ssh/config`:

```
Host job1-gate
    HostName 192.168.1.50
    User job
Host job1-worker
    HostName 10.66.0.2
    User job
    ProxyJump job1-gate
```

Your AI agent stays on the laptop, with its key. Allow it one command only: `ssh job1-worker ...`. The worker never sees the key. Do not forward your SSH agent. What comes back from the worker is untrusted text, so [your approval rules](model-rules.md) still count.

In the worker, send your tools through the gate:

```bash
export http_proxy=http://10.66.0.1:8899 https_proxy=http://10.66.0.1:8899
export HTTP_PROXY=$http_proxy HTTPS_PROXY=$https_proxy
unset no_proxy NO_PROXY
```

## 7. Practise, then prove it

Start with the practice app on the gate VM itself: `python3 practice/app.py`, with the practice `engagement.yaml`. It is on purpose insecure, so it listens only inside that VM.

Then run [prove.py](homelab/prove.py) in the worker. Name everything at home that matters:

```bash
sudo python3 prove.py --gate 10.66.0.1:8899 --allowed http://127.0.0.1:8801/ \
  192.168.1.10:8006 192.168.1.1:80 HOME-AUTOMATION:8123 CLUSTER:6443
```

It must end with "The worker is locked in." Any `LEAK` means: stop and repair. Then `sudo touch /opt/job/STOP` on the gate, and check that nothing works any more. Emergency brake from Proxmox: `qm stop 201`.

## 8. End of the job

1. Copy the evidence and `/var/log/scope-gate/gate.jsonl` to your [private client folder](../client/private-repo.md).
2. `qm stop 201; qm stop 202`, then `qm destroy 201 --purge; qm destroy 202 --purge`.
3. Check that no backup of these VMs exists. A backup job set to "all" takes them along, so exclude them.

## Before the first paid job

- [ ] Client data only on encrypted storage. A deleted disk on an SSD can leave traces.
- [ ] The full proof above, with the real `engagement.yaml`.
- [ ] Move the VPN to its own VM. It is the front door of your home and should not share a machine with home automation.
