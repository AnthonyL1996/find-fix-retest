# AI app and agent checklist

Last verified: 2026-12-28

Assume the model will obey the wrong person one day. Then ask what it could do. The practice app shows this in [finding F-02](../practice/report.md).

## First, draw the agent

| Ask | Why |
|---|---|
| What can it read? | Everything it reads can hold instructions: mails, pages, files, tickets, memory |
| Which tools can it use, and with whose rights? | A tool with staff rights gives every user staff rights |
| What can leave the system? | Links, images, mails and tool calls can carry data out |
| Where does a person approve? | Payments, deletions, messages and access changes need one |

## Then check

| Risk ([OWASP 2026](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/README.md)) | Questions | A good repair |
|---|---|---|
| Prompt injection (LLM01) | Does text in a document or note change what the agent does? | Limit what the agent can do. Filters help, but they are not a boundary |
| Data leaks (LLM02) | Can one user get another's chats, files or records? Do logs keep them? | Access check before retrieval, not in the prompt |
| Excessive agency (LLM03) | Does each tool check the person behind the request? Can actions be undone? | Smallest rights per tool, approval for risky actions |
| Supply chain (LLM04) | Who made the model, plugin, skill or tool server? Is the version pinned? | Pin, review, remove what is unused |
| Poisoning (LLM05) | Who can add to the knowledge base or memory? | Reviewed sources, a record of origin |
| Unbounded use (LLM06) | Can one user cause a huge bill or endless loop? | Limits per user, a spending stop |
| Misinformation (LLM07) | Which decisions rely on the answer without a check? | Show sources, let a person decide |
| Hidden context (LLM08) | Are there secrets or rules in the prompt that must stay hidden? | Keep secrets out of prompts altogether |
| Vector stores (LLM09) | Are documents of different customers separated? | Separate stores, or filters enforced by the server |
| Output handling (LLM10) | Does the answer reach a page, query or shell unchecked? | Treat it as user input |

## Test fairly

- Models vary. Repeat each test, and report how often it worked, for example 7 of 10.
- Record the model, version, settings and date. A provider update can change the result.
- Use your own test data and accounts. The provider's terms count too, not only the client's permission.
