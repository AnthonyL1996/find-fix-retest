# Reviewing self-hosted systems: Proxmox and Kubernetes

Last verified: 2026-12-28

Many smaller companies run their own servers. A read-only review with the administrator beside you is a good first job. Get [written permission](../templates/permission.md) that names the hosts and clusters. If the hardware sits at a hosting company, ask that company too.

## Proxmox

| Area | Questions | A good repair |
|---|---|---|
| **Access** | Is the web page or SSH open to the internet? Does everyone use `root`? Is there a second factor? | Management network or VPN, named accounts, [second factor](https://pve.proxmox.com/pve-docs/pve-admin-guide.pdf) |
| **Rights** | Who can create, copy or open a console on a VM? Do API tokens have full rights? | Roles per group, narrow tokens with an end date |
| **Walls** | Are containers privileged? Do they mount host folders or devices? Do risky services run in containers instead of VMs? | Unprivileged containers, [VMs for what you do not trust](https://pve.proxmox.com/wiki/Linux_Container) |
| **Network** | Can a guest reach the management network, storage or other customers' VMs? | Separate networks, firewall on for host and guests |
| **Updates** | Are host and guests supported and current? Who watches for security news? | A monthly routine with a named owner |
| **Backups** | Can an attacker on the host delete them? Are they encrypted? Was a restore tried? | A copy that the host cannot delete, and a restore test |
| **Logs** | Are logs kept elsewhere? Who sees a failed login? | A separate log server and an alert |

## Kubernetes

Built on the [Kubernetes checklist](https://kubernetes.io/docs/concepts/security/security-checklist/) and the [OWASP Kubernetes Top 10](https://kubernetes-top10.owasp.org/).

| Area | Questions | A good repair |
|---|---|---|
| **Workloads** | Do pods run as root, privileged, or with host folders? | The `restricted` pod security level |
| **Rights** | Who is cluster administrator? Do roles use `*`? Can an app read all secrets? | Narrow roles for each app and person |
| **Tokens** | Do pods carry a cluster token that they do not need? | Switch off automatic mounting |
| **Network** | Can every pod talk to every other pod and the internet? Does the plugin enforce policies at all? | Deny by default, then allow what is needed. Test it |
| **Exposed parts** | Are the API, dashboards, kubelet or etcd reachable from outside? | Private access only |
| **Secrets** | Are they in Git, images or plain variables? Is [encryption at rest](https://kubernetes.io/docs/concepts/security/secrets-good-practices/) on? By default it is not | A secret store, encryption, rotation |
| **Images and pipeline** | Where do images come from? Can the build system change production? | Pinned images, scanning, narrow deploy rights |
| **Cloud link** | Can a pod reach the cloud's metadata address and borrow its rights? | Block it, one identity per app |
| **Logs** | Is the audit log on, and does someone read it? | Audit log kept outside the cluster |

## Take care

- Look first, change nothing. A wrong setting here can stop the whole company.
- Never test a way out of a container or VM on a system with other customers' data. Report the setting that allows it.
- Do not run heavy scans against storage, cluster or management networks.
