---
name: leadboxer-webhooks
description: Receives LeadBoxer webhooks, a signed HTTPS message when a lead visits a website, enters a segment or gets a tag. Use when a project needs real-time lead alerts, website visit notifications in Slack or a CRM, or has to verify a LeadBoxer webhook signature.
license: MIT
---

# Receive lead events by webhook

This needs the LeadBoxer script on the website, because the events come from its visitors.

## 1. The endpoint

Accept `POST` with JSON over HTTPS (port 443 or 8443). In this order:

1. Read the **raw** body, before any JSON parsing.
2. Check the signature. If it is wrong, answer `401`.
3. Skip the message if you have seen its `webhook-id`. Messages can arrive twice, and out of order.
4. Answer `200` within 10 seconds. Do slow work, such as CRM calls, after that in the background.

Don't answer `410`, that switches the webhook off. Any other answer than `2xx` is sent again, 7 times in about 35 hours.

## 2. The signature

It follows [Standard Webhooks](https://www.standardwebhooks.com/), so its libraries work. By hand:

- Headers: `webhook-id`, `webhook-timestamp` (Unix seconds), `webhook-signature` (`v1,<base64>`, there can be several with a space between).
- Key: the secret **without** `whsec_`, base64-decoded.
- Signature: `base64(HMAC-SHA256(key, id + "." + timestamp + "." + rawBody))`.
- Refuse a timestamp more than 5 minutes off. Compare in constant time.

```typescript
import crypto from "node:crypto";

export function isValid(secret: string, headers: Record<string, string | undefined>, rawBody: string): boolean {
  const id = headers["webhook-id"];
  const timestamp = headers["webhook-timestamp"];
  const signature = headers["webhook-signature"];
  if (!id || !timestamp || !signature) return false;
  if (!(Math.abs(Date.now() / 1000 - Number(timestamp)) <= 300)) return false;
  const key = Buffer.from(secret.replace(/^whsec_/, ""), "base64");
  const expected = crypto.createHmac("sha256", key).update(`${id}.${timestamp}.${rawBody}`).digest();
  return signature.split(" ").some((part) => {
    const given = Buffer.from(part.split(",")[1] ?? "", "base64");
    return given.length === expected.length && crypto.timingSafeEqual(given, expected);
  });
}
```

Raw body: `await request.text()` in Next.js route handlers and Workers, `express.raw({ type: "application/json" })` in Express, `await request.body()` in FastAPI, `file_get_contents("php://input")` in PHP.

## 3. The message

```json
{
  "type": "lead",
  "timestamp": "2026-12-20T18:47:22Z",
  "data": {
    "trigger": "segment_entered",
    "datasetId": "...",
    "leadId": "1797612215220.231777512",
    "lead": {
      "email": "jane@acme.com",
      "name": "Jane Doe",
      "score": 72,
      "visits": 4,
      "lastVisit": { "url": "https://www.example.com/pricing", "channel": "Organic Search" },
      "location": { "country": "Netherlands", "city": "Amsterdam" },
      "tags": ["Hot"],
      "organization": { "name": "Acme BV", "domain": "acme.com", "industryName": "Computer Software", "employeeCountRangeName": "51-200" }
    }
  }
}
```

- `trigger` is `visited`, `segment_entered` or `lead_tag_added`.
- Fields only appear when they are known. Most visitors have no `email` or `name`, and some have no `organization`.
- Other types: `credits.threshold_reached` (`data.threshold` is 80 or 100) and `webhook.test`. Answer `200` to a type you don't know.

## 4. Create the webhook

```bash
curl -X POST https://api.leadboxer.com/v1/webhooks \
  -H "x-api-key: $LEADBOXER_API_KEY" -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/leadboxer/webhook", "eventTypes": ["lead"], "datasetId": "YOUR_DATASET_ID", "segmentId": 12345, "triggers": ["segment_entered"]}'
```

This changes the user's real account, so ask before you run it. The answer holds `id` and `secret`. **The secret is shown once:** store it as `LEADBOXER_WEBHOOK_SECRET`, not in the code. `GET /v1/datasets` lists the dataset ids.

Test it with `POST /v1/webhooks/{id}/test`, and look at `GET /v1/webhooks/{id}/deliveries`.

**Credits:** 1 per delivered lead event. Without a `segmentId`, every visit sends one, so suggest a segment. Test messages, failed attempts and credit alerts are free.

## No key yet?

A person has to sign up, an agent can't: https://signup.leadboxer.com/?from=agent-kit (free, the key comes by email).

Guide: https://developers.leadboxer.com/docs/webhooks-guide.md. Spec: https://api.leadboxer.com/v3/api-docs
