# Cloud review: AWS and Google Cloud

Last verified: 2026-12-28

Start with a **read-only review** of the configuration. It is safer than attacking, and finds a lot.

## Permission has two sides

- **The client** signs for their own accounts and projects.
- **The provider** has its own rules:
  - AWS [allows tests without prior approval](https://aws.amazon.com/security/penetration-testing/) for a list of permitted services, and only on the customer's own resources. Other services and some kinds of test need approval or are not allowed. Read the list before each job.
  - Google Cloud [does not ask for notice](https://support.google.com/cloud/answer/6262505?hl=en), but its acceptable use policy applies and tests may touch only the customer's own projects.

## Ask for safe access

| | AWS | Google Cloud |
|---|---|---|
| **How** | A role in the client's account, with [an external ID](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html) and an end date. No access keys | Your own named account, with an end date. No service account key |
| **Rights** | Read-only, such as the [SecurityAudit](https://docs.aws.amazon.com/IAM/latest/UserGuide/temporary-delegation-policy-evaluation-guidelines.html) policy | Read-only viewer roles for security settings, as narrow as possible |
| **Check** | It cannot read customer files or secrets | The same |

## Questions to answer

| Area | Both | AWS | Google Cloud |
|---|---|---|---|
| **Identity** | Who is administrator? Second factor everywhere? Old users and keys? | Is the root user locked away? Do roles allow `*`? Who can assume them? | Are [basic roles](https://docs.cloud.google.com/iam/docs/using-iam-securely) such as Owner and Editor used? Do [default service accounts](https://docs.cloud.google.com/iam/docs/best-practices-service-accounts) have them? |
| **Storage** | Is anything public by mistake? Who can list and read? | S3 Block Public Access, bucket policies | Public access prevention, uniform access on buckets |
| **Network** | What can the internet reach? Are databases and admin ports closed? | Security groups open to everyone | Firewall rules open to everyone |
| **Secrets** | Are secrets in code, variables, images or build logs? | Secrets Manager or Parameter Store used? | Secret Manager used? |
| **Build pipeline** | Who can deploy? Do builds hold long-lived keys? | Short-lived roles for the build system | Workload identity federation |
| **Logs** | Would they notice? Who gets the alert? | CloudTrail in every region | Audit logs, data access logs where needed |
| **AI services** | Which data goes to the model? Which rights does the agent have? Is there a spending limit? | Bedrock access and logging | Vertex AI access and logging |
| **Recovery** | Are backups kept apart, and was a restore tried? | | |

For clusters, also use the [Kubernetes list](self-hosted.md).

## Never without a separate yes

Changing settings, reading customer data, using keys you find, creating resources that cost money, or load tests. If you find a live key, do not use it. Call.
