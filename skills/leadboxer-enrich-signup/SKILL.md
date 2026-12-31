---
name: leadboxer-enrich-signup
description: Adds company and person details to a sign-up, form or CRM record with the LeadBoxer API, from a work email or company domain. Use when a project needs company enrichment, firmographics, lead enrichment, email to person lookup, or people with a certain job title at a company.
license: MIT
---

# Enrich sign-ups and records

## Choose the lookup

| You have | You want | Call | Credits |
| --- | --- | --- | --- |
| a domain, or a work email | the company: industry, size, address, LinkedIn | `GET /v1/domain-lookup?domain=example.com` | 10 |
| a work email | the person: name, job title, seniority, location | `POST /v1/email-lookup` `{"email": "jane@example.com"}` | 50 |
| a domain and job titles | the people at that company | `POST /v1/persona-lookup` `{"domain": "example.com", "jobTitles": ["Head of Marketing"], "limit": 5}` | 10 |
| a person's LinkedIn address, or name and domain | their work email | `POST /v1/persona-email-lookup` `{"linkedinUrl": "https://www.linkedin.com/in/..."}` or `{"firstName", "lastName", "domain"}` | 25 |

Base address `https://api.leadboxer.com`, key in the `x-api-key` header. **`404` means nothing was found. It is free and is not an error.**

Start with the domain lookup for a sign-up form. It is the cheapest and answers most questions. Add the email lookup only when the person's role matters, for example to route a lead to sales.

## Answers

Domain lookup: `organizationName`, `organizationDomain`, `organizationIndustryName`, `organizationEmployeeCountRangeName` (such as `51-200`), `organizationDescriptionShort`, `organizationAddress.organizationCountry`, `organizationAddress.organizationCity`, `organizationSocialLinks.organizationLinkedinUrl`.

Email lookup: `fullName`, `headline`, `linkedinUrl`, `seniority`, `jobFunction`, `location`, `experience[]`.

Persona lookup: `total` and `people[]` with `fullName`, `title`, `location`, `country`, `linkedinUrl`, `workEmailAvailable`. Ask for an email only when `workEmailAvailable` is true.

Any field can be missing. Never make one required in your types or your database.

## Rules to build in

1. **Server only.** Read the key from `LEADBOXER_API_KEY`. Never put it in browser code, a URL or a repository.
2. **Never stop a sign-up.** Do the lookup after you saved the user, in a background job if the project has one, or with a timeout of 5 seconds. On any error, go on without the details.
3. **Skip personal addresses** (gmail.com, outlook.com, icloud.com and so on). Their domain says nothing about the company.
4. **Store answers, 30 days at most,** by domain or email. LeadBoxer's terms ask you to look them up again or delete them after that. Save the date with the data. Store "nothing found" for a day too.
5. **Rate limits per minute, per account:** domain 100, email 30, persona 30, persona email 30. On a `429`, wait the number of seconds in `Retry-After`.
6. **Protect the form.** A bot that sends thousands of addresses uses up the credits. Add a captcha or a limit per visitor.
7. **Free plan and trial have a monthly cap** on persona lookups. The API answers `403` with an explanation when it is reached.
8. **Privacy:** details about a person are personal data. Tell the user they need a legal basis, and to mention it in their privacy policy. Send emails with `POST`, not `GET`, so they don't end up in logs.

## Example

```typescript
const PERSONAL = new Set(["gmail.com", "outlook.com", "hotmail.com", "yahoo.com", "icloud.com", "proton.me", "gmx.com", "aol.com"]);

export async function companyByEmail(email: string) {
  const domain = email.trim().toLowerCase().split("@")[1];
  if (!domain || PERSONAL.has(domain)) return null;
  const response = await fetch(`https://api.leadboxer.com/v1/domain-lookup?domain=${encodeURIComponent(domain)}`, {
    headers: { "x-api-key": process.env.LEADBOXER_API_KEY! },
    signal: AbortSignal.timeout(5_000),
  });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`LeadBoxer answered ${response.status}`);
  const data = await response.json();
  return {
    name: data.organizationName as string,
    domain,
    industry: data.organizationIndustryName as string | undefined,
    employees: data.organizationEmployeeCountRangeName as string | undefined,
    country: data.organizationAddress?.organizationCountry as string | undefined,
  };
}
```

## No key yet?

A person has to sign up, an agent can't: https://signup.leadboxer.com/?from=agent-kit (free, the key comes by email). Test with `leadboxer.com`.

Spec: https://api.leadboxer.com/v3/api-docs. Guide: https://developers.leadboxer.com/docs/ip-email-company-lookup.md
