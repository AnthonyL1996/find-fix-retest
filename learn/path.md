# Study path

Last verified: 2026-12-28

Learn by doing: read a little, break a practice app, write the finding, repair it. Writing and repairing are part of the job from day one. The week numbers are our estimate for about eight hours a week. Move on when you pass the [gate](gates.md), not when the week ends.

| Weeks | Learn | Practise | Make |
|---|---|---|---|
| 1 | The whole job, small | The [practice engagement](../practice/README.md) | Your own copy of the report |
| 2 to 4 | HTTP, sessions, access control, login flaws | [PortSwigger Web Security Academy](https://portswigger.net/web-security) (free) | Notes: one page per flaw, with its repair |
| 5 to 6 | APIs: object, property and function access | [OWASP crAPI](https://owasp.org/projects/crapi) on your own machine | Two findings in the [finding format](../practice/findings/F-01.yaml) |
| 7 to 8 | Injection, uploads, server-side requests, configuration | [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/) on your own machine | A full report, reviewed by someone else |
| 9 to 10 | AI apps: prompt injection, tool rights, data leaks | The assistant in the practice app, then an AI app that you built | A threat model and tests for one agent |
| 11 to 12 | Clients: scoping, calls, difficult news | Role-play the [client stages](../client/stages.md) with a friend | A complete set of filled-in templates |

## Certificates

- **Burp Suite Certified Practitioner** fits web work. The exam takes four hours and needs a Burp Suite Professional subscription ([PortSwigger](https://portswigger.net/web-security/certification/how-it-works)).
- Later, look at certificates that your target clients name in their tenders. Ask three of them first.

## Rules while you learn

- Practise only on your own machine, on training sites, or in bug bounty programmes, within their written rules.
- A public website is never a practice target.
- Solve a lab yourself before you ask an AI. Then let it explain what you missed.
