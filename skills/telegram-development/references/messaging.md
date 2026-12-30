# Native messages and interaction design

Sources: [Bot features](https://core.telegram.org/bots/features), [regular formatting](https://core.telegram.org/bots/api/formatting.md), [rich formatting](https://core.telegram.org/bots/api/rich-messages.md), [Bot API](https://core.telegram.org/bots/api). Review baseline: 10.5; establish live contracts before use.

## Choose the surface and feedback first

| Situation | Native feedback | Durable result |
| --- | --- | --- |
| Fast command, confirmation or error | No extra progress message | `sendMessage` / callback answer |
| Private bot chat, incremental text/AI | `sendMessageDraft`, initially empty text | `sendMessage` |
| Private bot chat, structured incremental response | `sendRichMessageDraft`, optional thinking block | `sendRichMessage` |
| Noticeable wait, group/supergroup, Business, media processing/upload | `sendChatAction` with actual action and context | Appropriate send/edit method |
| User-specific interaction from a shared message | `answerCallbackQuery`, ephemeral reply or edit | Ephemeral state where supported |
| Channel / channel direct messages | No chat action or private draft; use a deliberate status/final flow | Appropriate channel method |
| Compact interactive card / complex app | Widget bridge / Mini App state | Widget state / app backend |

Do not send “please wait” clutter when native indicators suffice. Use regular text/entities for simple chat, rich messages for structured reports, widgets for compact interactive cards and Mini Apps for complex applications. An editable status message is a deliberate fallback for unavailable native features, not the default.

### Chat actions

The indicator lasts at most five seconds and is cleared by incoming bot messages. If work will take noticeable time, send once at start, then refresh around every four seconds while active (engineering default, not an API guarantee). Map to actual output: `typing`, `upload_photo`, `record_video`, `upload_video`, `record_voice`, `upload_voice`, `upload_document`, `choose_sticker`, `find_location`, `record_video_note`, `upload_video_note`. Neither channels nor channel direct messages support this method. Forward the actual `business_connection_id` and `message_thread_id` where applicable (supergroups and private bots with topics enabled). Never infer permission/chat type from a numeric ID alone.

Implement a scoped cancellable heartbeat with deadline, not a forever loop: start alongside work, stop/await it in finally on success, error, timeout or cancellation, then deliver final result. Avoid duplicate heartbeats for the same context; respect 429/retry_after, don't block final reply on indicator failure. In serverless handlers do not rely on an unawaited loop surviving request completion; use documented execution/deadline/task semantics. Do not retry unknown final delivery blindly.

### Native streaming and stop

- Draft methods belong to private bot chats, use an integer private `chat_id` (positive), optional thread and a nonzero integer `draft_id` unique to that active generation. Keep the same ID across its successive draft updates to animate changes. Do not send a Business connection or channel/group chat in this request.
- Start ordinary generation with `text: ""` (native thinking placeholder); stream snapshots of accumulated text within the 4096-character post-entity limit. Start rich generation with e.g. `{"rich_message":{"html":"<tg-thinking>Preparing a response</tg-thinking>"}}`, or a block `{"type":"thinking","text":"Preparing a response"}` in the blocks array. The thinking block is draft-only; use neutral status, never internal chain-of-thought or sensitive data.
- Prefer coalesced, throttled snapshots rather than one API call per token. Keep markup structurally complete with safe escaping; use plain text until valid rich blocks are available. Drafts cannot directly upload files or explicitly upload media by URL; use compatible previously uploaded media and verify markup media behavior.
- Enable `can_stop` when users can cancel. Provide `keep_on_stop` only with a deliberate partial-result policy. Consume `Update.stopped_message_generation` (`MessageGenerationStopped.chat`, optional `message_thread_id`, `draft_id`); check allowed_updates and dispatcher support. Correlate with the exact bot/chat/thread/generation, atomically transition to stopped, cancel upstream generation/tools where possible, and suppress late updates. Stop is not a request to resume later. A retained draft still expires or disappears on send; persist a cleaned partial result only if the product explicitly promises it.
- A draft is a temporary preview (~30 seconds), not chat history. On normal completion, serialize a clean final `sendMessage` or `sendRichMessage` (with the original thread/context); remove all thinking blocks/tags. Do not accidentally send the final response twice. Coordinate stop versus finalization, deduplicate update/retry/restart, record unknown delivery separately. On error, stop the stream and give an appropriate concise final error if still active.
- If the required SDK or chat cannot use drafts, use supported `sendChatAction` and/or one debounced editable message with explicit cancellation where useful. Handle not-modified and throttling; don't silently replace a private flow with a public message. Test the fallback independently.

Synthetic payloads (method bodies, do not send without authorization):

```json
{"chat_id":1,"draft_id":42,"text":"","can_stop":true}
```
```json
{"chat_id":1,"draft_id":42,"rich_message":{"html":"<tg-thinking>Preparing a response</tg-thinking>"},"can_stop":true}
```
```json
{"chat_id":1,"rich_message":{"markdown":"## Result\n\nReady."}}
```

## Rich Messages and regular formatting

- `sendRichMessage`, `editMessageText(rich_message=...)`, `InputRichMessageContent` for inline results. `InputRichMessage` selects exactly one of `html`, `markdown` or `blocks`; for HTML/Markdown, `media` can bind explicit media IDs. Don't pass regular parse_mode/entities with rich content. Inline results use previously uploaded files; inline edits and drafts have upload restrictions. Regular MarkdownV2/HTML/entities are separate contracts.
- Budget by parsed message: up to 32768 UTF-8 characters (not raw HTML byte length), 500 total blocks including nested/list/table content, 16 nesting levels, 50 media attachments and 20 table columns. Split large documents at semantic boundaries; don't truncate syntax, formulas or tables. The local validator checks only obvious structural bounds, not rendered markup or full nested schema.
- Prefer headings, lists, actual compact tables (`InputRichBlockTable.is_compact`), disclosure `<details>`, expandable quotes (10.5 uses `blocks` rather than text), LaTeX formulas, references/footnotes, anchors, media captions, `<tg-collage>`, `<tg-slideshow>`, `<tg-map>`. Media is separate blocks; table cells use inline formatting. Check exact tag attributes and media permissions, spans and nesting in the current grammar.
- Embed `<tg-button>` and `<tg-button-row>` where useful, including rich link style. Ordinary inline/reply keyboard buttons and rich buttons have distinct fields/types; use native styles (primary/success/danger where supported), copy_text, disabled and callback data as applicable. Localized date/time with `<tg-time>` or date_time entity; use `message_effect_id` only for supported private chat sends. Quote rich text using `ReplyParameters.quote_rich_texts` and UTF-16 quote position according to the current contract.
- Render typed application data rather than concatenate untrusted HTML/Markdown. Escape according to representation, restrict URLs/media/attachment IDs and disallow model-generated arbitrary buttons/payment actions. Check UTF-16 entity offsets, emoji/RTL, whitespace, nesting, accessibility, localization and malformed content. Explicit ordinary text+keyboard fallback if a confirmed capability is absent; don't send both by default.

## Ephemeral interactions

Use `EphemeralMessageParameters` for user-specific responses where supported; no promise of delivery to offline users. Hidden commands can use `BotCommand.is_ephemeral`. For an ordinary targeted ephemeral send, supply chat_id and receiver_user_id. For callback-only replies (10.4+) use callback_query_id without receiver_user_id (chat_id may be omitted and is ignored); channel direct messages are excluded. With replace_callback_query_message=true the response appears in place of the shared original for that user. It does not globally edit the original. Still call answerCallbackQuery. Callback from an already ephemeral message needs the appropriate editEphemeralMessageText/Media/Caption/ReplyMarkup, not replacement; use deleteEphemeralMessage when needed. Scope state by verified user/chat and ephemeral message ID; never leak into a public fallback.

```json
{"ephemeral_message_parameters":{"callback_query_id":"example-callback","replace_callback_query_message":true},"rich_message":{"markdown":"## Your result"}}
```

## Verification

Run the helper's live table + semantic validation, or explicit --offline static checks for reviewed methods; follow [verification](verification.md). Assert serialized payload and handler call sequences with mocked transport: fast response (no heartbeat), slow action heartbeat/context/cleanup, cancellation and timeout, stream ID reuse, stop race/dedup/late deltas, clean final send, rich upload restrictions, private/Business/group/channel and ephemeral privacy. Test unknown delivery and wrapper/client fallback. Authorized real Telegram clients establish visual/native behavior, not a browser mock.
