# Agent setup

Last verified: 2026-12-28

Agents are good helpers here. In one study, on a university network, the best AI setup placed second against ten professionals, with [82% of its reports valid](https://arxiv.org/abs/2512.09882) and more false alarms than people. So: let them search widely, and let a person decide.

They can also be attacked. In another study, a booby-trapped target ran its own code inside the worker of the testing agent [in 97.8% of runs](https://arxiv.org/abs/2606.24496), and from there sometimes reached the host. Build as if that will happen to you.

```mermaid
flowchart LR
    You([You: scope, approval, stop file]) --> Planner[Planner: reads notes, no tools on targets]
    Planner -->|small tasks| Worker[Worker: disposable, no secrets]
    Worker -->|all traffic| Gate{{Scope gate}}
    Gate -->|agreed only| Target[(Client test system)]
    Worker -->|raw results, untrusted| Verifier[Fresh verifier]
    Verifier --> You
    You --> Report[Report builder]
```

## Building blocks

| Block | Rule |
|---|---|
| **Worker** | A throwaway container or VM for each client and job. No keys, no home folder, no other client's files |
| **Scope gate** | The only way out. [Enforces](../tools/README.md) hosts, ports, dates, speed and the stop file. The worker cannot change it |
| **Secrets** | Test passwords only, valid for this job only. Model keys stay outside the worker |
| **Results** | Treat them as untrusted text. Do not run files that came from a target. Copy results out through one checked folder |
| **Verifier** | A fresh agent that tries to disprove the finding. Then you |
| **Memory** | Nothing carries over between clients |

[compose.yml](compose.yml) shows the network layout: the worker has no route out except through the gate. It is an example. Only its syntax was checked, so try the test below on your own machine first. For Proxmox and Kubernetes, see [your own lab](self-hosted.md).

## Prove it before each job

1. From the worker, open an agreed address: it works.
2. Open any other address, and resolve an outside name: both fail.
3. Create the stop file: open connections end.
4. Look for keys and client files in the worker: none.
