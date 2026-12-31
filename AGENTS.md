# LeadBoxer API

Copy this part into the `AGENTS.md` or `CLAUDE.md` of a project that uses LeadBoxer.

---

## LeadBoxer

This project uses the LeadBoxer API (`https://api.leadboxer.com`) to find companies by IP address, enrich domains and work emails, and receive leads.

- Key: environment variable `LEADBOXER_API_KEY`, sent in the `x-api-key` header. Server code only, never in the browser, a URL or the repository.
- Lookups: `GET /v1/ip-lookup?ip=` (20 credits), `GET /v1/domain-lookup?domain=` (10), `POST /v1/email-lookup` (50), `POST /v1/persona-lookup` (10), `POST /v1/persona-email-lookup` (25). Free when nothing is found.
- Nothing found: the IP lookup answers 200 without `ipDomain`, the others answer 404. Neither is an error.
- Store answers and reuse them, 30 days at most (LeadBoxer's terms). Repeated calls are charged again.
- Rate limits per minute: IP and domain 100, the others 30. On a 429, wait `Retry-After` seconds.
- A failed lookup must never stop a page, a sign-up or a job: use a timeout and go on without the data.
- Calls work on a real account. Ask before you create, change or delete something, and don't run paid lookups in tests: use a stand-in answer.
- Don't guess fields. Spec: https://api.leadboxer.com/v3/api-docs. All guides: https://mcp.leadboxer.com/llms-full.txt
