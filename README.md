# LeadBoxer agent kit

Teaches your coding agent to build with the [LeadBoxer API](https://developers.leadboxer.com): find the company behind an IP address, enrich sign-ups, and receive leads by webhook. Works with Claude Code, Codex, Cursor and other agents that read skills or `AGENTS.md`.

## Install

```bash
npx skills add leadboxer/agent-kit
```

Then ask, for example:

> Add the company behind each visitor to our access log. Use LeadBoxer, and store the answers.

You need an API key: [get one free](https://signup.leadboxer.com/?from=agent-kit) by email, and set it as `LEADBOXER_API_KEY`.

## What is in it

| | Use it for |
| --- | --- |
| [`leadboxer-ip-lookup`](skills/leadboxer-ip-lookup/SKILL.md) | Which companies visit my site or call my API? |
| [`leadboxer-enrich-signup`](skills/leadboxer-enrich-signup/SKILL.md) | Add company and person details to a sign-up or CRM record |
| [`leadboxer-webhooks`](skills/leadboxer-webhooks/SKILL.md) | Get a message when a lead visits, enters a segment or gets a tag |
| [`AGENTS.md`](AGENTS.md) | A short text to paste into your project |
| [`cursor/leadboxer.mdc`](cursor/leadboxer.mdc) | The same as a Cursor rule. Copy it to `.cursor/rules/` |
| [`mcp/`](mcp) | Let your agent do lookups itself |

The skills tell the agent to keep your key on the server, to reuse answers for up to 30 days as our terms allow, and never to let a failed lookup break your page.

Complete projects to start from: [leadboxer/examples](https://github.com/leadboxer/examples).

Something wrong or missing? Open an issue, or mail [support@leadboxer.com](mailto:support@leadboxer.com).
