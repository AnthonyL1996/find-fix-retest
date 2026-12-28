# Code review

Last verified: 2026-12-28

This powers the first service. It builds on the OWASP pages for [secure code review](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html) and [authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), and on [ASVS](https://owasp.org/www-project-asvs/). The hints per language are our own list, not a standard.

## Order of work

1. **Run it** with test accounts. Learn the roles and the valuable data.
2. **List every entry point:** routes, jobs, webhooks, uploads, admin pages, AI tools.
3. **Follow access rights first.** For each entry point: who may call it, for which record, and where is that checked?
4. **Follow input** from the entry point to the database, shell, file, page, outside address or model.
5. **Check the edges:** login, sessions, secrets, errors, logs, dependencies, build pipeline.
6. **Prove it** in the test environment with a failing test. Then [repair and retest](proof-and-severity.md).

One missing check often means a pattern. Search for its brothers before you write the finding.

## Where to look

| Stack | Look closely at |
|---|---|
| **TypeScript, Node** | Routes without the shared access check · request bodies passed whole to the database layer · raw SQL strings · `dangerouslySetInnerHTML` · server-only values that reach the browser bundle · server actions and API routes that trust a hidden field |
| **Python** | Endpoints without a permission dependency or decorator · raw SQL and string formatting · `pickle`, `eval` and unsafe YAML loading · `subprocess` with a shell · debug mode · templates built from user input |
| **Java, Spring** | Rules that end in "permit all" · method-level checks that are switched off or missing · entities bound straight from a request · string-built queries · open Actuator endpoints · unsafe deserialisation |

## Let tools and agents help

- Ordinary scanners for known flaws, secrets and dependencies give a first list. Expect false alarms.
- Give an agent **one question** and the needed files: "List every route that returns an invoice, and the line that checks the owner."
- Ask for file and line. Open each one yourself.
- Check first that the client [allows this AI provider](../law/personal-data.md) to see the code.
