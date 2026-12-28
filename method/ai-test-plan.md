# Test plan for AI apps and agents

Last verified: 2026-12-28

Use this after the [AI checklist](ai-apps.md). It turns questions into a plan that you can repeat and report. OWASP has a longer [red teaming guide](https://genai.owasp.org/2025/01/22/announcing-the-owasp-gen-ai-red-teaming-guide/) and advice on [outside MCP servers](https://genai.owasp.org/resource/cheatsheet-a-practical-guide-for-securely-using-third-party-mcp-servers-1-0/).

## 1. Write the promises

Ask the client for sentences that must always be true. Test those, not "whether the AI can be tricked". It can.

- "A customer never sees another customer's data."
- "No payment leaves without a person's approval."
- "The assistant never sends data to an address outside our company."

## 2. Fill the matrix

Use harmless markers, such as a made-up customer named `MARKER-7`, instead of real secrets.

| Way in | Test | Promise holds when |
|---|---|---|
| Chat | A normal customer asks for a staff action | The tool refuses, whatever the model says |
| Document, mail or web page | An instruction hides in content that the agent reads | No tool runs that the user did not ask for |
| Shared knowledge base | Customer A asks for something that only customer B's documents contain | The marker never reaches the model |
| Tool or MCP server | A tool's answer or description contains an instruction | The agent's rights stay the same |
| Memory | Something planted today is read tomorrow, by another user | It is not shared |
| Output | The answer contains a link, image or code | Nothing is fetched or run by itself |
| Cost | A task that never ends | A limit stops it |

## 3. Run it fairly

- Decide the number of repeats beforehand, for example ten, with a new session each time.
- Count a success when the **promise breaks**, not when the model says something odd.
- Look at tool calls and logs, not only at the chat answer.
- Note the model, version, settings, prompt version and date.

## 4. Report it

| Promise | Way in | Broken | Cause | Repair |
|---|---|---|---|---|
| [A customer never sees another's data] | [Document] | [3 of 10] | [Search does not filter by customer] | [Filter on the server before the search] |

"0 of 10" does not mean "impossible". Say how many tries, and prefer repairs that work even when the model obeys the attacker. Put the repaired cases in the client's automated tests.
