# Telegram verification and security

## Evidence tiers
1. Current official API and installed SDK contract checked: method/type/changelog, actual wrapper availability, runtime and client release; record source/version and drift.
2. Static/unit: lint/type/build; payload validation against actual serialization; token/PII scans; Markdown/HTML escaping, UTF-8/UTF-16 relevant limits and fallback; auth tampering, invalid inputs, stale callbacks, permissions.
3. Integration: real application dispatcher with fake update and API transport, no production token; every changed interaction exercises expected calls, acknowledgement, final response and negative cases. Test duplicate/reordered updates, 429/retry_after, unknown delivery, crashes/restart, concurrency, mutations once, no leaked secrets, state isolation. Use existing tools instead of installing competing frameworks.
4. Authorized test bot and target Telegram clients: real chat types, Rich Messages, Widgets, Mini App native bridge, payments in test environment, permission/fallback and mobile/desktop theme; capture sanitized evidence. Test server is not production.
5. Authorized live deploy: verify target, exact deployed revision/config, healthy flow, migration and logs; report untested clients/features and operational risk.

Never report a stronger evidence tier than performed. The bundled helper checks docs/metadata, selected payload semantics and widget budgets/profile heuristics; it is not a full schema validator, transport simulator, sanitizer, security scanner or proof of end-to-end conformance. Offline results never establish API freshness.

## Security checklist
- Bot token, webhook secret, Mini App raw initData, tgcloud CLI token, user sessions, wallet/payment data and personal records never in client bundles, logs, URLs in evidence or commits. Store with verified platform secret mechanism and scope; redact API errors and rotate compromised keys through authorized process.
- Validate sender/user/chat/thread/business connection, bot identity, ownership and permission at effect boundary; stale button or forged update is not authority. Verify webhook secret and restrict ingress; no sensitive group reply fallback.
- Treat HTML, model output, widget inputs, URLs and fetched documents as untrusted. Prevent markup injection, XSS, SSRF, unsafe URL fetching/redirects, prompt injection, shell injection and excessive resource use. If user content flows into an agent, quote it as data; do not let chat requests grant operational privileges. Admin allowlist, explicit action-bound approval, expiry/replay protection and auditable state.
- Use structured redacted logs, bounded queues, metrics for errors/429/duplicate/latency, correlation IDs not raw user text. Establish retention, privacy, delete/export needs and incident recovery. Delegate general dependency/supply-chain checks to existing security skills.
