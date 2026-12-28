# Your own lab: Proxmox and Kubernetes

Last verified: 2026-12-28

Run the [agent setup](architecture.md) on your own hardware. Client data stays with you, and you can throw a whole job away afterwards. This page is the design. **Already have a Proxmox server? Follow the [step-by-step setup](homelab.md).** We have not run either on real hardware.

## Which one for what

| Use | Choice |
|---|---|
| **Client jobs** | **Proxmox, with a new VM per job.** It is the simplest strong wall. Proxmox itself says that [full virtual machines isolate better](https://pve.proxmox.com/wiki/Linux_Container) than containers, which share the host's kernel |
| Several workers in one job | Kubernetes inside VMs that belong to that job |
| Practice apps | Either one, on a network without internet |
| Your own AI models | A separate VM with the GPU. Workers never get a login to it |

**Never put two clients in one cluster.** A namespace is a room divider, not a wall.

## Proxmox layout

```mermaid
flowchart LR
    Admin([Your laptop]) --> Mgmt[Management network: Proxmox, backups]
    subgraph Job[One job: own network, own VMs]
      Worker[Worker VM] --> Gate[Gate VM: scope gate, two network cards]
    end
    Gate -->|agreed only| Target[(Client test system)]
    Admin -->|control and results| Gate
```

1. **Networks.** A management network, and a separate bridge or VLAN for each job. The job network has no gateway, no address on the Proxmox server and no route to your home, office or management network.
2. **Gate VM.** One card in the job network, one towards the internet. Packet forwarding stays off, so only the [scope gate](../tools/README.md) passes traffic. The Proxmox firewall limits it to the client's addresses as a second lock.
3. **Worker VM.** A clone of a clean template, connected to the job network only. No shared folders, no clipboard, no keys.
4. **Proxmox itself.** Reachable from the management network only, with a second factor, its own admin account and current updates.
5. **End of the job.** Export the evidence, then destroy the VMs, disks, snapshots **and backups**. Keep job VMs out of the normal backup plan from the start.

Do not run Docker for client work in a Proxmox container. Proxmox [recommends a VM for that](https://pve.proxmox.com/pve-docs-8/pve-admin-guide.html).

## Kubernetes layout

[job.yaml](k8s/job.yaml) is an example for one job. The worker can reach the gate and nothing else, not even DNS.

- Your network plugin must support network policies. Without that, a policy [has no effect](https://kubernetes.io/docs/concepts/services-networking/network-policies/) and gives no warning. Test it.
- The namespace enforces the `restricted` [pod security level](https://kubernetes.io/docs/concepts/security/security-checklist/).
- No pod gets a [token for the cluster](https://kubernetes.io/docs/concepts/security/application-security-checklist/).
- For stronger walls, add a sandbox runtime such as gVisor or Kata Containers.
- **Stop everything:** `kubectl -n job-example scale deployment gate --replicas=0`. A stop file in a ConfigMap also works, but can take a minute to arrive.

## Prove it before each job

Run these from the worker:

- [ ] An agreed address works through the gate.
- [ ] The same address without the gate fails.
- [ ] A public address, your router, the Proxmox page, the cluster's API and the cloud address `169.254.169.254` all fail.
- [ ] An outside name does not resolve.
- [ ] After a stop, nothing works.

## Can I host the AI model too?

Yes, and it helps with clients who do not want their code at a provider. Compare it on your [practice findings](../practice/README.md) first: a weaker model that misses things costs more than it saves. The rules stay the same: scope gate, a person repeats each finding, and the model's licence must allow the work. For serving models, see the [agent-field-guide](https://github.com/AnthonyL1996/agent-field-guide).
