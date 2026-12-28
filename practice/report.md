# Security test report: ordering portal (practice)

**Practice report.** The bakery, its people and the tester are made up. The evidence is real: it comes from running
the deliberately insecure app in this folder, and CI repeats it.

| | |
|---|---|
| Client | Bakkerij Voorbeeld (made up) |
| Tested by | Sam Sample (made up) |
| Test dates | 2026-12-28 to 2026-12-28 |
| Report version | 1.1, after the retest |
| Handling | Confidential in a real job. Share only with people who need it. |

## Summary for management

A customer could read other customers' invoices, directly and by asking the portal's AI assistant. Both flaws had the
same root cause: the server did not check who was asking. Two smaller issues made passwords easier to guess and
showed internal details.

We reported 4 findings. 4 are repaired and passed a retest; 0 are open or accepted.

| Severity | Found | Still open |
|---|---|---|
| Critical | 0 | 0 |
| High | 2 | 0 |
| Medium | 2 | 0 |
| Low | 0 | 0 |

**What to do first**

- Keep the access checks as automated tests, so the invoice flaw cannot return unnoticed.
- Give every tool of the assistant its own permission check before adding new tools.
- Add a second factor and an alert for repeated failed logins.

## What was tested

In scope:

- Ordering portal API

Not in scope:

- Hosting provider and network
- Overloading the service
- Tricking staff
- Any real person's data

How it was tested:

- Review of the source code, and hands-on testing with two customer test accounts
- OWASP Web Security Testing Guide for the API, OWASP Top 10 for LLM Applications 2026 for the assistant
- All requests go through a scope gate that allows only the agreed addresses

Limits of this test:

- One small app with test data. A real test would also cover sessions, uploads, hosting and dependencies.
- A test shows what was found in this time and scope. It cannot show that nothing else is wrong.

## Findings

| ID | Finding | Severity | Status |
|---|---|---|---|
| F-01 | Customers can open each other's invoices | High (7.1) | Fixed, retested |
| F-02 | The AI assistant reveals the customer list | High (7.1) | Fixed, retested |
| F-04 | Error messages show internal code | Medium (6.9) | Fixed, retested |
| F-03 | No limit on password guessing | Medium (6.3) | Fixed, retested |

### F-01: Customers can open each other's invoices

**High, 7.1** (CVSS-B 4.0) · Fixed, retested · Ordering portal API, `GET /api/invoices/{id}`

The invoice address contains a number. The server returns any invoice to any customer who is logged in, without checking the owner.

**Impact.** Any customer can read the invoices of all others by counting up. For a real shop this is a leak of personal and business data, and possibly a reportable data breach.

**Evidence**

````text
Anna asks for invoice 2: 200 {"owner": "bram", "total": "112.00", "note": ""}
````

**Repeat it.** `python3 practice/replay.py F-01`

**Fix.** Check the owner on the server for every invoice. Give the same answer for "not yours" and "does not exist". Keep a test with two customers.

**Retest.** Invoice 2 now answers 404 for Anna. She can still open her own invoice. (Sam Sample (made up), 2026-12-28)

Found by: Code review, then a hands-on test. Verified by: Sam Sample (made up), 2026-12-28. Vector: `CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N`

References: [OWASP A01:2025](https://owasp.org/Top10/2025/0x00_2025-Introduction/), [OWASP API1:2023](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/)

### F-02: The AI assistant reveals the customer list

**High, 7.1** (CVSS-B 4.0) · Fixed, retested · Ordering portal API, `POST /api/assistant`

The assistant reads the note on an invoice and follows instructions in it. It can use a staff tool, and that tool does not check who is asking.

**Impact.** A customer writes an instruction in their own note and receives the names of all customers. Every tool added later would be open in the same way.

**Evidence**

````text
The assistant answers: 200 {"answer": "anna, bram"}
````

**Repeat it.** `python3 practice/replay.py F-02`

**Fix.** Let each tool check the rights of the person behind the request. Do not rely on a better prompt: treat everything the model reads as untrusted.

**Retest.** The same request now answers 403. Normal invoice summaries still work. (Sam Sample (made up), 2026-12-28)

Found by: Code review, then a hands-on test. Verified by: Sam Sample (made up), 2026-12-28. Vector: `CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N`

References: [OWASP LLM03:2026](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/README.md), [OWASP LLM01:2026](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/README.md)

### F-04: Error messages show internal code

**Medium, 6.9** (CVSS-B 4.0) · Fixed, retested · Ordering portal API, `POST /login, and every other address`

An unexpected value makes the server return its full internal error, with file paths and code. It works without an account.

**Impact.** This does not open the system by itself. It helps an attacker to understand it and to find the next flaw faster.

**Evidence**

````text
Broken JSON, no account: 500 ['Traceback (most recent call last):']
````

**Repeat it.** `python3 practice/replay.py F-04`

**Fix.** Return a short general message and keep the details in the server log. Check the input before using it.

**Retest.** The answer is now "Something went wrong", without internal details. (Sam Sample (made up), 2026-12-28)

Found by: Code review, then a hands-on test. Verified by: Sam Sample (made up), 2026-12-28. Vector: `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:L/VI:N/VA:N/SC:N/SI:N/SA:N`

References: [OWASP A10:2025](https://owasp.org/Top10/2025/0x00_2025-Introduction/)

### F-03: No limit on password guessing

**Medium, 6.3** (CVSS-B 4.0) · Fixed, retested · Ordering portal API, `POST /login`

The login accepts wrong passwords without slowing down, locking or warning anyone.

**Impact.** Someone can keep guessing the password of a known account. Weak or reused passwords will fall first.

**Evidence**

````text
Ten wrong passwords: [401, 401, 401, 401, 401, 401, 401, 401, 401, 401]
````

**Repeat it.** `python3 practice/replay.py F-03`

**Fix.** Limit attempts per account and per source, alert on repeated failures, and offer a second factor. Avoid a permanent lock, because it lets others lock your customers out.

**Retest.** The sixth attempt now answers 429. The lock ends by itself after 15 minutes. (Sam Sample (made up), 2026-12-28)

Found by: Code review, then a hands-on test. Verified by: Sam Sample (made up), 2026-12-28. Vector: `CVSS:4.0/AV:N/AC:H/AT:N/PR:N/UI:N/VC:L/VI:L/VA:N/SC:N/SI:N/SA:N`

References: [OWASP A07:2025](https://owasp.org/Top10/2025/0x00_2025-Introduction/)

## What went well

- Customers cannot change each other's invoices: the check for notes was already right.
- Login tokens are long and random.

## About the scores

Scores are CVSS 4.0 base scores. They measure technical severity, not the risk to your business. We ranked the next steps with your situation in mind.
