# Proof and severity

Last verified: 2026-12-28

## A finding is ready when

- [ ] It is in scope, and the test log shows it.
- [ ] A person repeated it from the written steps, starting fresh.
- [ ] The evidence is the smallest that proves it, without personal data.
- [ ] The impact says what someone could really do, not the worst thing imaginable.
- [ ] The repair is concrete and fits their technology.
- [ ] There is a check that shows the flaw now and its absence after the repair.

The [report builder](../tools/README.md) refuses a finding without evidence, replay, a named tester or a retest behind "fixed". It cannot see whether the tester really looked. That part is your honour.

## Scores

Use [CVSS 4.0](https://www.first.org/cvss/) base scores and give the vector, so that others can check it. The score measures severity, [not risk](https://nvd.nist.gov/vuln-metrics/cvss). Put the business context beside it and use both to order the repairs.

## Words for certainty

| Say | When |
|---|---|
| "Confirmed" | You repeated it |
| "Likely, not confirmed" | You saw signs and could not or may not go further |
| "Not tested" | Out of time or out of scope |

Never write "secure" or "no vulnerabilities". Write "we found none of these in this scope, in these days".
