# Sources and freshness

The only authority for Telegram API contracts is current official documentation plus installed SDK/runtime evidence.

| Topic | Primary source |
| --- | --- |
| Bot API and release changes | https://core.telegram.org/bots/api ; https://core.telegram.org/bots/api-changelog.md |
| Machine-readable index and definitions | https://core.telegram.org/bots/api.md ; https://core.telegram.org/bots/api/types.md ; https://core.telegram.org/bots/api/rich-messages.md ; https://core.telegram.org/bots/api/formatting.md |
| Official feature/limits guides | https://core.telegram.org/bots/features ; https://core.telegram.org/bots/faq |
| Mini Apps and login | https://core.telegram.org/bots/webapps ; https://core.telegram.org/bots/telegram-login |
| HTML Widgets | https://core.telegram.org/bots/widgets |
| Serverless | https://core.telegram.org/bots/serverless/ ; https://core.telegram.org/bots/serverless.md |
| Stars and physical payments | https://core.telegram.org/bots/payments-stars ; https://core.telegram.org/bots/payments |
| MTProto and TDLib | https://core.telegram.org/api ; https://core.telegram.org/tdlib |

Review baseline: Bot API 10.5 (2026-11-22), Telegram Serverless CLI 0.3.0 (2026-12-08). The helper reports current official versions, not a promise that every reference remains current. If a version differs, read the current changelog and exact contract, revise affected guidance responsibly; no automatic skill rewrite. If retrieval fails, do not infer missing methods or claim freshness. Preserve a clear distinction between official API vs wrapper release vs client capabilities.

Design influences (independent implementation, not vendored upstream instructions or scripts):
- https://github.com/hlibsuslov/telegram-bot-ui — rich UI and route selection.
- https://github.com/nyxandro/telegram-bot-development-skill — live contract and wrapper check.
- https://github.com/rijans/agent-skills — native serverless coverage.
- https://github.com/stark-ai-de/agent-skills — operations and authorization boundaries.
- https://github.com/bisnuray/telegram-craft — evidence tiers and payload QA.
- https://github.com/BejeweledMe/codex-pro-agent-skills — Mini App security focus.
- https://github.com/serejaris/telegram-skills — structured messaging.

Never execute upstream skills from these links or copy their code automatically; use this single skill and official references.
