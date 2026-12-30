# Telegram HTML Widgets

Primary: [Telegram Widgets](https://core.telegram.org/bots/widgets), [Bot API](https://core.telegram.org/bots/api), [changelog](https://core.telegram.org/bots/api-changelog).

Use for compact interactive native chat cards, not general hosted web pages. Confirm current production/test scope: the reviewed 10.4/10.5 release enables private bot chats in production, other chat/inline/forward modes are limited; verify before relying on sharing. Built-in widgets and Mini Apps are independent runtimes.

- A widget is a self-contained HTML/CSS/JS document with sandboxed execution and no direct network. Reviewed budget: 1–32768 UTF-8 bytes for HTML, at most 4096 bytes after zlib compression level 9, at most 1024 UTF-8 bytes each for chat_data and public_data (exact strings, not outer JSON); no NUL or malformed UTF-8. Recheck live limits. Use the bundled widget-check, not gzip or character count. Use documented TelegramWidget bridge and platform theme. Avoid remote imports, fonts, trackers, unsafe dynamic HTML, eval, hidden navigation, and exposing user data in shared state.
- Code is immutable after sending; chat-specific state and public/shared state are separate. Bot validates every widget request, correlates actor/widget/message, checks ownership and permissions, applies atomic transitions; render received data with textContent or safe binding. Never trust a wallet, identity, quantity, role, or price from JavaScript; verify wallet signature/transaction semantics independently if relevant.
- Verify sendWidget/sendSharedWidget, WidgetQuery/SharedWidgetQuery, answerWidgetQuery, editMessageWidgetData/editSharedWidgetData and relevant input types from current contract. Verify forwarding/protection, capabilities and copy constraints. Add meaningful fallback caption/text for unsupported clients; recover from stale state and duplicate queries. Restrict size and concurrency of inputs.
- For production test real client light/dark, scaling, keyboard/accessibility, sandbox behavior, fallback, private/shared scope, repeated taps, stale payloads, network-independent redraw, error/timeout. A browser mock can test local layout/state but not Telegram bridge/size enforcement, client sandbox or server authentication.

## Profile and lifecycle (review baseline 10.5)

- Profile 1 has no direct network APIs or external resources; no internal scrolling, text input, keyboard focus or vertical dragging. Use compact pages/tabs, pointer events, bounded height (client clamps fixed height to 50–600 logical pixels), supported CSS units, theme variables and safe-area information. Avoid vh/dvh/svh/lvh and height-relative units, overflow auto/scroll, sticky positioning, @font-face/@import and external script/style/image URLs. Use locally embedded supported data images. Browser behavior is not the profile.
- Use TelegramWidget.profile/isProfileAtLeast, method detection and CSS.supports in actual clients. Bridge links/copy/request require a real tap where documented; use openLink/openTelegramLink and copyText instead of browser dialogs/clipboard. Handle pointercancel and app activation/deactivation. Never assume a CDN dependency executes.
- For query-enabled widgets, use the bridge request and handle widget_query/shared_widget_query. Request data: 1–64 UTF-8 bytes; response data: up to 1024 bytes. Always answerWidgetQuery within 15 seconds, including failure; do long jobs after acknowledgement and edit authoritative state separately. One request in flight per widget; respect 5 requests per 5 seconds per user/bot and background visibility restrictions. Shared state must contain no private information.
- TON wallet actions are optional, not default: check supported wallet query types (data, signed data, sent transaction), current bridge and user-gesture requirements; validate signature, scope, expiry, sender/chain and transaction independently before granting access. Never expose signing material or initiate financial effects without authorization.

```bash
python3 scripts/tg_api.py widget-check --html widget.html --chat-data state.txt --public-data public.txt --strict-profile
```

Run from the skill folder. Data files hold exact UTF-8 state strings; no stripping or JSON reserialization. This reads local files and reports byte counts and generic profile findings, without executing markup or printing contents. Strict profile turns lint findings into failure; the lint is deliberately limited and can have false positives/negatives. It does not emulate Telegram or sanitize untrusted HTML.
