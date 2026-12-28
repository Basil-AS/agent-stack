# Native messages and interaction design

Sources: [Bot features](https://core.telegram.org/bots/features), [rich message formatting](https://core.telegram.org/bots/api/rich-messages.md), [Bot API](https://core.telegram.org/bots/api).

## Select the surface
- Plain/regular text suits short status, confirmations and errors; regular HTML/MarkdownV2 or entities are not Rich HTML/Markdown.
- Rich Messages suit structured reports, catalogs, documentation, AI responses: real headings, ordered lists, tables, details, quotations, mathematical expressions, media, collage/slideshow, maps, anchors and native rich controls where documented. Prefer modern formatting rather than pseudo-tables made of monospace or repeating messages.
- Widgets suit interactive, live compact cards; Mini Apps suit larger forms, browsing, complex state, dashboards or rich workflows. Don't add a Mini App solely to show a table.

## Rendering and payload
- Verify sendRichMessage, editing methods, InputRichMessage, RichBlock/InputRichBlock, rich buttons, media binding and quoting in the current API. InputRichMessage chooses exactly one content representation: HTML, Markdown or outgoing blocks. Never mix regular parse_mode with rich content. Markdown supports a Telegram-defined subset; HTML is an allowlist, not browser DOM/CSS. Verify every tag/attribute and current limits; table cells use inline formatting, media is separate blocks.
- Render typed application data rather than concatenate untrusted HTML/Markdown. Escape according to target representation; restrict URL schemes, media sources and attachment reference IDs; don't let arbitrary model output create buttons/payment actions or raw HTML. Explicit entities must respect Telegram's offset encoding and ranges. Test emoji, RTL, whitespace, nesting, unicode and malformed content.
- Choose one coherent screen hierarchy, clear action labels, localization, accessible text alternatives, consistent navigation/back/cancel, feedback, and recoverable errors. Check whether colored/disabled buttons, custom emoji, copy/deep links, rich button rows and private/ephemeral callbacks are supported in the exact context. Never put secrets in group-visible messages; use verified scope or private chat.
- Media: prefer stable file IDs/explicit Telegram media binding where documented; validate source URLs and separate rich media blocks. Handle clients that cannot display a feature with an explicit conventional text+keyboard fallback; don't send both by default.

## Streaming AI
- Verify native draft methods (sendMessageDraft/sendRichMessageDraft), their parameters, stable draft ID, permitted chat/thread contexts, thinking block and generation-stop update. Use native draft for progressive content and final delivery where available. Rate-limit/coalesce deltas; preserve complete blocks, bound payload and handle stop/disconnect/error. Only one final message per operation; cancellation is terminal for that generation and does not trigger a retry that resumes output. Never expose private reasoning; display short neutral progress.
- When native drafts are unavailable, use one editable message with debounced updates and a cancel action; handle message-not-modified, throttling and finalization. Test slow/downstream errors, repeated callbacks, old clients, malformed partial markup, final text and stop.

## Verification
Validate actual serialized method/parameters against current docs; exercise representative payloads in real framework tests (mock API transport), then authorized test clients for rich visual layout, accessibility, media/buttons, privacy, streaming and fallback. Never claim rendered browser HTML reproduces Telegram UI exactly.
