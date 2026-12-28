# Three services

Start with the first. It uses what you can do today and brings the clients for the other two.

## 1. Security review and repair

**For:** companies with a web app, an API or an AI feature, and no security team.
**You do:** read the code and configuration, test in a copy with test accounts, repair what is agreed, add tests.
**They get:** a report, repaired code in pull requests, a test for each repair, and a call to explain it.
**You need:** [gate 1](../learn/gates.md), written permission, code access, a test environment.
**Call it a review.** It is not a penetration test, and the report says so.

## 2. Web and API penetration test, with a senior tester

**For:** companies whose customers ask for a test report. Belgian organisations under NIS2 [pass requirements on to their suppliers](https://chambers.com/practice-guides/guides/cybersecurity-2026/belgium/trends-and-developments).
**You do:** test the running system from outside and with test accounts, within the signed scope.
**They get:** a report, a call within the hour for urgent findings, one retest and a retest letter.
**You need:** [gate 2](../learn/gates.md), and a senior tester who shares responsibility for the result.

## 3. Your own tests, including AI agents

**For:** the same clients, and companies that put AI agents into production.
**You do:** lead the test. For AI, test what the agent can reach, whom it obeys and what it can leak.
**They get:** the same, plus a map of the agent's rights and a list of actions that need a person.
**You need:** [gate 3](../learn/gates.md).

## Good additions

- **Retest and yearly check:** the easiest work to sell, because the client already knows you.
- **Secure build support:** a few hours a month on design and pull requests. Do not later test your own work as if you were independent. Say so, or bring in someone else.

## Subsidy in Flanders

VLAIO pays part of a cybersecurity improvement track. In October 2026 [Sectricity](https://sectricity.com/blog/pentest-subsidies-belgium/) reported 50% for SMEs, for projects from EUR 7,100 to 39,900; check the current rate. The client must use [a provider that VLAIO selected](https://www.vlaio.be/nl/nieuws/krijg-ook-2026-vlaio-steun-om-te-investeren-cyberveiligheid). Working as a subcontractor of one could be a way in: ask them.

The older `kmo-portefeuille` [stops on 1 January 2027](https://www.vlaio.be/nl/nieuws/budget-kmo-portefeuille-is-uitgeput), and its 2026 budget is used up. Do not promise it to clients.
