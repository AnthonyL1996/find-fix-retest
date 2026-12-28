# Find, fix, retest

**A pentest playbook for a one-person security practice.**

How a full-stack developer learns security testing, uses AI agents safely, and sells it as a service in Belgium and the EU. From the first lab to the signed scope, the report, the repair and the retest.

**Start here:** run the [practice engagement](practice/README.md). It takes you through a whole job on a deliberately insecure app: scope, test, report, repair and retest.

## Why a developer has a head start

You already read code, know how logins and APIs are built, and can repair what you find. Many reports stop at the finding. This practice sells the finding **and** the repair.

## The map

| Folder | What you find there |
|---|---|
| [learn/](learn/path.md) | The study path, the gate for each stage and [working with a mentor](learn/mentor.md) |
| [services/](services/offers.md) | Three services, what each delivers, and [how to price them](services/pricing.md) |
| [client/](client/stages.md) | [The first three clients](client/first-three.md), every stage of a job, [how to communicate](client/communication.md), [difficult moments](client/difficult-moments.md), [incident hand-over](client/incident-handover.md) and the [private repository](client/private-repo.md) |
| [law/](law/belgium.md) | Belgian rules, [personal data](law/personal-data.md), [questions for your lawyer and insurer](law/lawyer-and-insurer.md) |
| [method/](method/overview.md) | How to test [web and APIs](method/web-and-api.md) and [AI apps](method/ai-apps.md), review [code](method/code-review.md), [AWS or Google Cloud](method/cloud.md) and [Proxmox or Kubernetes](method/self-hosted.md), plan [AI tests](method/ai-test-plan.md), [proof and severity](method/proof-and-severity.md) and [evidence](method/evidence.md) |
| [agents/](agents/architecture.md) | A safe setup, [your own lab on Proxmox or Kubernetes](agents/self-hosted.md), [workflows](agents/workflows.md) and [rules for AI models](agents/model-rules.md) |
| [templates/](templates/README.md) | Intake, proposal, permission, rules of engagement, updates, retest letter |
| [tools/](tools/README.md) | The scope gate and the report builder |
| [sources.md](sources.md) | Every source, with what it is used for |

## Five rules that never bend

1. **No signed permission, no test.** Not even a quick look.
2. **The scope is enforced outside the AI.** A prompt is not a boundary.
3. **A person repeats every finding** before the client sees it.
4. **Stop and call** when something breaks, or when you meet real personal data or signs of a real attacker.
5. **Client data never enters this repository.** It is public.

## What is proven, and what is not

- Tested in CI: the scope gate, the report builder, and all four practice findings before and after the repair.
- CI builds the [homelab network](agents/homelab.md) with Linux namespaces and tries to break out of it.
- Not tested: the container and Kubernetes setups, the Proxmox commands on a real server, and a paid job. The method is built from the listed sources and has no client results yet.
- The legal pages are preparation for a talk with a lawyer. They are not legal advice.

## Licence

[MIT](LICENSE). The linked sources have their own licences.
