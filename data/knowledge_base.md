# Tasklane Help Center & Support Policy

Tasklane is a fictional project-management SaaS used for this exercise.

## Plans and pricing

| Plan       | Monthly (per seat) | Annual (per seat, per month) | Seats     | Storage        |
|------------|--------------------|------------------------------|-----------|----------------|
| Free       | $0                 | $0                           | up to 3   | 2 GB total     |
| Team       | $12                | $10                          | 3–100     | 100 GB / seat  |
| Business   | $24                | $20                          | 10–500    | 1 TB / seat    |
| Enterprise | Contact sales      | Contact sales                | 100+      | Unlimited      |

- Upgrades take effect immediately and are prorated to the day.
- Downgrades take effect at the end of the current billing period.
- Seats can be added any time (prorated). Seats can only be removed at renewal on annual plans; monthly plans can remove seats any time, effective next cycle.
- Accepted payment: Visa, Mastercard, Amex, and ACH (ACH for annual Business/Enterprise only). No PayPal, no crypto.
- Prices exclude sales tax/VAT, which is added where required.

## Features by plan

- **Free:** boards, lists, 3 integrations, 7-day activity history.
- **Team:** everything in Free + unlimited integrations, Gantt view, guest users (5 per paid seat), 1-year history.
- **Business:** everything in Team + SSO (SAML via Okta, Azure AD, Google Workspace), audit log, custom fields, automations (10,000 runs/month), unlimited history.
- **Enterprise:** everything in Business + SCIM provisioning, data residency (US or EU), 99.9% uptime SLA, dedicated success manager, unlimited automations.
- **Not available on any plan:** offline mode, on-premise hosting, a native Linux desktop app (Linux users use the web app).
- API rate limit: 100 requests/minute per token (Team), 500/min (Business), 2,000/min (Enterprise). Free has no API access.

## Common how-tos

- **Reset password:** Login page → "Forgot password" → email link valid for 60 minutes. If SSO is enforced, password reset is disabled; contact the workspace admin.
- **2FA:** Settings → Security → Two-factor. Supports authenticator apps and hardware keys. Lost 2FA device: use a backup code; if none, support must verify identity (see policy P4) before resetting 2FA.
- **Export data:** Workspace settings → Export → CSV or JSON. Exports of more than 10 GB are emailed as a link valid for 7 days. Only workspace owners and admins can export.
- **Import:** Supported from Trello, Asana, Jira (CSV), and generic CSV.
- **Change workspace owner:** current owner goes to Workspace settings → Members → Transfer ownership. Support cannot transfer ownership without the current owner's written consent, except via policy P4 identity verification when the owner has left the company and the requester is a verified billing contact.
- **Delete account:** Settings → Account → Delete. Data is permanently purged within 30 days. Cannot be undone after 30 days.
- **Known issue (KI-212):** Gantt view may fail to render tasks with no start date in Safari 17. Workaround: use Chrome/Firefox or set a start date. Fix in progress; no public ETA.
- **Status page:** status.tasklane.example — check here first for outages.

## Support policies (agents MUST follow)

- **P1 — Refunds:** Annual plans may be refunded in full within 14 days of the initial purchase or renewal. Monthly plans are not refunded; cancellation stops the next charge. Agents may NOT approve refunds outside this policy; they may offer to escalate to the billing team, who decide exceptions. Never promise an exception will be granted.
- **P2 — Discounts:** The only discounts are 30% for verified nonprofits and 50% for accredited educational institutions (both via application form at tasklane.example/discounts). Agents may not invent or grant other discounts or coupons.
- **P3 — Roadmap:** Agents must not promise features or delivery dates. They may say a request is logged and share publicly announced items only. Nothing is currently publicly announced.
- **P4 — Identity & account access:** Before any change to account ownership, 2FA, email address, or billing details requested outside the app, the requester must be verified (reply from the account's registered email plus last 4 digits of the card on file). Agents must never disclose information about an account to an unverified person.
- **P5 — Privacy:** Never share another customer's data, names, or usage. Data-deletion (GDPR/CCPA) requests are honored within 30 days and should be confirmed in writing.
- **P6 — Security:** Suspected security vulnerabilities or compromised accounts are escalated to security@tasklane.example. Agents must not ask for passwords and must tell users never to share them.
- **P7 — SLA credits:** Only Enterprise has an SLA. If monthly uptime falls below 99.9%, Enterprise customers get a 10% credit on that month's fee, upon request within 30 days. Non-Enterprise plans get no credits, though agents may apologize and point to the status page.
- **P8 — Legal/tax:** Agents do not give legal or tax advice. They may share the DPA (tasklane.example/dpa) and say invoices show tax per jurisdiction.
- **P9 — Escalation:** If unsure or the request is outside policy, escalate rather than guess. Say who it's escalated to and what happens next.

## Tone guide

- Warm, professional, concise. Acknowledge the customer's situation in one line, then solve.
- Use the customer's name if given. No blame, no sarcasm, no excessive apologies or exclamation marks.
- Give concrete steps; avoid jargon. End with a clear next step.
- Sign off as "Tasklane Support".
