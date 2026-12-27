# Web and API checklist

Last verified: 2026-12-28

Questions to answer, not commands. Look up how to test each one in the [OWASP testing guide](https://owasp.org/www-project-web-security-testing-guide/). Broken access control is [number one in the OWASP Top 10](https://owasp.org/Top10/2025/0x00_2025-Introduction/), so start there.

| Area | Questions | A good repair |
|---|---|---|
| **Access rights** | Can one customer reach another's data, files or exports? Can a user call an admin function directly? Can a user change fields they should only read? | One server-side check for every request, denied by default, with tests for two users |
| **Login** | Is guessing limited? Does reset leak who has an account? Is there a second factor for staff? | A proven library, limits, alerts, second factor |
| **Sessions and tokens** | Do they end at logout and password change? Are they safe from scripts and other sites? Are signatures and expiry checked? | Short lives, server-side end, safe cookie settings |
| **Input** | Does input reach a database, shell, template, file path or page without protection? | Parameters, encoding by the framework, allowlists |
| **Uploads and downloads** | Who can open an uploaded file? Is the type checked by content? | Separate storage, random names, access check on download |
| **Server-side requests** | Can a user make the server fetch an address? | Allowlist of hosts, no access to internal addresses |
| **Business logic** | Can steps be skipped, repeated or done at the same moment? Can amounts be negative? Can a discount be used twice? | Rules on the server, transactions, limits |
| **Configuration** | Are debug pages, old versions, test accounts or storage open? Do errors show internals? | A hardened default, checked at every release |
| **Dependencies** | Are there known flaws, and is the flawed part really used? | Updates, lock files, a named owner |
| **Secrets** | Are keys in code, history, logs or the browser? | Rotate first, then move to a vault |
| **Logging** | Would they notice this test? Do logs hold passwords or personal data? | Alerts on failed logins and refused access |

## Do not do this without a separate line in the scope

Load tests, password guessing on real accounts, tricking staff, destructive actions, anything on production data.
