---
name: leadboxer-ip-lookup
description: Finds the company behind an IP address with the LeadBoxer API. Use when a project needs to identify the companies visiting a website, calling an API or showing up in server logs (IP to company, reverse IP lookup, visitor identification, B2B website visitors).
license: MIT
---

# Identify companies by IP address

## The call

```
GET https://api.leadboxer.com/v1/ip-lookup?ip=193.8.9.0
x-api-key: <key>
```

IPv4 and IPv6 both work. A shortened answer:

```json
{
  "ipOrganization": "BNP Paribas S.A.",
  "ipDomain": "group.bnpparibas",
  "ipUsageType": "COM",
  "ipIsp": "BNP Paribas S.A.",
  "ipRange": "193.8.9.0/24",
  "ipCountryCode": "CH",
  "ipCity": "Basel"
}
```

- **`ipDomain` is missing when no company was found.** The status is still 200. Test for `ipDomain`, not for the status. This happens a lot: home and mobile connections have no company.
- `ipOrganization` can be missing while `ipDomain` is there. Fall back to the domain for the name.
- `ipUsageType`: `COM` company, `EDU` education, `GOV` government, `ISP`, `MOB` and `ISP/MOB` providers, `DCH` data centre. Skip `DCH` if you only want office visitors. Treat unknown values as unknown.
- The answer has no industry or size. For those, send `ipDomain` to `GET /v1/domain-lookup?domain=...`.

## Rules to build in

1. **Server only.** Read the key from the environment variable `LEADBOXER_API_KEY`. Never put it in browser code, a mobile app, a URL or a repository.
2. **Store answers, 30 days at most.** Each call that finds a company costs 20 credits, also for an IP you asked before. Store by IP address, and store "nothing found" too, for a day. LeadBoxer's terms allow 30 days: after that, look it up again or delete it.
3. **Never hold up a page.** Use a timeout of 1 to 2 seconds or do the lookup in the background. On any error, go on without a company.
4. **Rate limit:** 100 calls a minute per account. On a `429`, wait the number of seconds in the `Retry-After` header.
5. **Use the real visitor address.** Behind a proxy, take it from the header your own proxy sets (`cf-connecting-ip` on Cloudflare, or the entry your load balancer adds to `x-forwarded-for`). A client can fake any other header.
6. **Skip private addresses and known bots** before you call.
7. **Privacy:** an IP address can be personal data. Tell the user they need a legal basis, and consent where required, to look up visitors from the EU and UK. The lookup names companies, never persons: don't build a feature that claims to name an individual from an IP address.

## Example

```typescript
interface Company { name: string; domain: string }

export async function companyByIp(ip: string): Promise<Company | null> {
  const response = await fetch(`https://api.leadboxer.com/v1/ip-lookup?ip=${encodeURIComponent(ip)}`, {
    headers: { "x-api-key": process.env.LEADBOXER_API_KEY! },
    signal: AbortSignal.timeout(2_000),
  });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}`);
  const data = await response.json();
  return data.ipDomain ? { name: data.ipOrganization ?? data.ipDomain, domain: data.ipDomain } : null;
}
```

Put a cache around it (rule 2), and catch errors where you call it (rule 3).

## Errors

JSON with `type`, `title`, `status` and `detail`. `400` invalid address, `401` key missing or wrong, `402` out of credits, `429` too many calls.

## No key yet?

A person has to sign up, an agent can't: https://signup.leadboxer.com/?from=agent-kit (free, the key comes by email). Test with `193.8.9.0`.

Spec: https://api.leadboxer.com/v3/api-docs. Tracking a whole website instead of single IP addresses? The LeadBoxer script does it without code: https://developers.leadboxer.com/docs/javascript-sdk.md
