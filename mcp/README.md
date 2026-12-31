# LeadBoxer MCP servers

Two servers, for two jobs.

| Server | Address | For |
| --- | --- | --- |
| LeadBoxer | `https://mcp.leadboxer.com/mcp` | Doing lookups in a chat or an agent: companies by IP address or domain, people by email or job title |
| API docs | `https://developers.leadboxer.com/mcp` | Searching our docs while you write code. No key needed |

Claude Code:

```bash
claude mcp add --transport http leadboxer https://mcp.leadboxer.com/mcp
claude mcp add --transport http leadboxer-docs https://developers.leadboxer.com/mcp
```

The first one opens a page to connect your LeadBoxer key. For Cursor, copy [`mcp.json`](mcp.json) to `~/.cursor/mcp.json`. Every other client: [setup guide](https://developers.leadboxer.com/docs/mcp).
