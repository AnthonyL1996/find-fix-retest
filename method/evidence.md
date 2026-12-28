# Evidence

Good evidence lets someone else repeat your finding, and protects you in a dispute.

| Step | Do this |
|---|---|
| **Take little** | One request and one answer are often enough. Use your own test accounts |
| **Name it** | `F-01_2027-03-04_1405_invoice-owner.txt`: finding, date, time, subject |
| **Note the context** | Account used, address, version, and the step before it |
| **Blur** | Remove names, tokens and passwords before the evidence enters a report. Cover them fully; blurred text can sometimes be read |
| **Seal it** | Write down a SHA-256 checksum the same day: `shasum -a 256 FILE` |
| **Store it** | Encrypted, per client, as in the [private repository](../client/private-repo.md) |
| **Delete it** | On the agreed date, backups included, and confirm it in the [closing note](../templates/closing.md) |

Keep the gate log as well. It shows what you did not touch.
