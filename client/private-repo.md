# The private repository

Everything about real clients lives here, never in the public repository. This is our suggested layout.

```text
business/      prices, contract terms, insurance, lawyer's answers
clients/
  2027-03-name/
    engagement.yaml     scope, dates, contacts: drives the scope gate and the report
    signed/             permission, rules of engagement, data agreement
    findings/           one file per finding
    evidence/           encrypted, see the evidence page
    log/                gate log and your own notes
    report.md
```

## Rules

- One encrypted folder or repository per client. A subcontractor sees only the job they work on.
- Second factor on every account. No client files on a phone.
- Keep evidence and signed papers out of Git history: Git never really forgets. Use an encrypted store, and note where it is.
- Do not open the folder in an AI tool unless [the contract names that tool](../law/personal-data.md).
- Set the deletion date on day one, as a calendar entry. Backups count too.

Method for evidence: [evidence](../method/evidence.md).
