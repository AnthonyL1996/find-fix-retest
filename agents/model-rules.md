# Rules for AI models

Last verified: 2026-12-28

Permission from your client does not change your AI provider's rules. Check both before each job.

## Claude

According to [Anthropic's help page](https://support.claude.com/en/articles/14604842-real-time-cyber-safeguards-on-claude):

- Reviewing code, patching known issues and sorting alerts work with the ordinary models.
- Proving exploits and running authorised penetration tests can be blocked by default.
- The Cyber Verification Program can lift some blocks. **Individuals can apply for Defense Access only.**
- **Red Team Access**, which covers authorised penetration tests, is for organisations. A small firm needs, among other things, a registration of at least a year, two testers with offensive certificates, and a recent statement of work, report or client reference. An accreditation such as CREST, or a recent CVE credit, is another route.
- Everyone in the program must accept that data is retained. Tell your client.
- Work for clients needs a separate approval for external use.

## What this means for each service

| Service | Use of Claude today |
|---|---|
| 1. Review and repair | Good fit: reading code, writing tests and repairs, drafting reports |
| 2. Test with a senior tester | Planning, notes, sorting results and reports. Ordinary tools and people do the attacking steps |
| 3. Your own tests | The same, until your firm qualifies for the access that covers more |

Do not rephrase a blocked request to get around a block. It breaks the terms, and a client's job is a bad place to lose your account. Apply for access, or do that step with ordinary tools.

## For every provider

- Do the terms allow security testing for clients?
- Where is the data stored, for how long, and is it used for training?
- Does the client agree in writing that this provider sees their code or data?
