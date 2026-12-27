# Method

Last verified: 2026-12-28

1. **Understand.** Draw the system: users, roles, data, integrations, AI tools. Ask what would hurt most.
2. **Plan.** Turn that into a list of checks from the [web and API](web-and-api.md) and [AI app](ai-apps.md) lists. Mark what you leave out, and why.
3. **Prepare.** Test accounts for every role, two per customer role. Scope gate on. Stop file tried.
4. **Scan.** Let ordinary tools do the broad, repeatable work, slowly and within the scope.
5. **Test by hand.** Spend most of the time on access rights and business logic. Tools are weak there.
6. **Verify.** A person [repeats every finding](proof-and-severity.md).
7. **Report, repair, retest.**

## Standards to build on

| Standard | Use it for |
|---|---|
| [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/) | How to test. The stable version is 4.2, and 5.0 is in development |
| [OWASP ASVS 5.0](https://owasp.org/www-project-asvs/) | What good looks like. Best base for reviews and repairs |
| [OWASP Top 10:2025](https://owasp.org/Top10/2025/0x00_2025-Introduction/) | A shared language with clients. Not a checklist |
| [OWASP API Security Top 10](https://owasp.org/API-Security/) | API flaws |
| [OWASP Top 10 for LLM Applications 2026](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/README.md) | AI apps |
| [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/) | AI agents with tools |

Name the standard and its version in every report. Say which parts you covered.

## Keep a test log

Time, target, action, result. It protects you when something breaks, and it shows the client what you did. The scope gate writes one for all traffic, without query strings or bodies.
