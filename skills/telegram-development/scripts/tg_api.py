#!/usr/bin/env python3
"""Read-only Telegram docs freshness, contract and local SDK metadata checks."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
from html.parser import HTMLParser
import importlib.metadata
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib

HOST = "core.telegram.org"
BASE = "https://" + HOST
BASELINES = {"bot": ("10.5", "November 22, 2026"),
             "serverless": ("0.3.0", "December 8, 2026")}
DOCS = {
    "changelog": "/bots/api-changelog.md",
    "bot-api": "/bots/api.md",
    "types": "/bots/api/types.md",
    "rich-messages": "/bots/api/rich-messages.md",
    "mini-apps": "/bots/webapps.md",
    "widgets": "/bots/widgets.md",
    "serverless": "/bots/serverless.md",
    "features": "/bots/features.md",
    "faq": "/bots/faq.md",
    "formatting": "/bots/api/formatting.md",
    "payments": "/bots/payments.md",
    "stars": "/bots/payments-stars.md",
    "login": "/bots/telegram-login.md",
}
MAX_DOC = 4 * 1024 * 1024
MAX_JSON = 2 * 1024 * 1024
IDENT = re.compile(r"[A-Za-z][A-Za-z0-9]{0,127}\Z")
NODE_PACKAGES = (
    "grammy", "@grammyjs/types", "telegraf", "gramio", "@gramio/types",
    "node-telegram-bot-api", "@tgcloud/cli", "@tgcloud/bot",
    "@tma.js/sdk", "@tma.js/sdk-react", "@telegram-apps/sdk",
)
PYTHON_PACKAGES = ("aiogram", "python-telegram-bot", "pyTelegramBotAPI",
                   "telethon", "pyrogram", "kurigram")


class CheckError(Exception):
    """Expected verification failure, never interpreted as an absent method."""


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def safe_url(url: str) -> bool:
    parsed = urllib.parse.urlsplit(url)
    return (parsed.scheme == "https" and parsed.netloc == HOST and
            parsed.path.startswith("/bots/") and not parsed.query and not parsed.fragment
            and not parsed.path.startswith("//") and not any(
                part in {".", ".."} for part in parsed.path.split("/")) and
            "%" not in parsed.path and "\\" not in parsed.path)


class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not safe_url(newurl):
            raise CheckError("Official source redirected outside allowed documentation paths")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(path: str) -> tuple[str, str]:
    url = BASE + path
    if not safe_url(url):
        raise CheckError("Invalid official documentation path")
    opener = urllib.request.build_opener(OfficialRedirect)
    request = urllib.request.Request(
        url, headers={"User-Agent": "telegram-development/1.0 docs-check",
                      "Accept": "text/markdown, text/plain;q=0.9"},
    )
    try:
        with opener.open(request, timeout=20) as response:
            if not safe_url(response.geturl()):
                raise CheckError("Unexpected final documentation URL")
            data = response.read(MAX_DOC + 1)
    except urllib.error.HTTPError as error:
        raise CheckError(f"Official documentation HTTP {error.code}; verify {url} manually") from None
    except (urllib.error.URLError, OSError, TimeoutError):
        raise CheckError(f"Official documentation unavailable: {url}") from None
    if len(data) > MAX_DOC:
        raise CheckError("Official document exceeds read limit")
    try:
        body = data.decode("utf-8-sig")
    except UnicodeError:
        raise CheckError("Official document is not UTF-8 markdown") from None
    if not re.match(r"\s*# ", body):
        raise CheckError(f"Unexpected document format; verify {url} manually")
    return body, url


def bot_release(body: str) -> tuple[str, str]:
    if not body.lstrip().startswith("# Bot API changelog"):
        raise CheckError("Bot API changelog title changed")
    entry = re.search(r"^#### ([^\r\n]+)\s*$", body, re.M)
    if not entry:
        raise CheckError("Could not establish latest Bot API release date")
    section = re.split(r"^#{3,4} ", body[entry.end():], maxsplit=1, flags=re.M)[0]
    version = re.search(r"^\*\*Bot API (\d+\.\d+(?:\.\d+)?)\*\*\s*$", section, re.M)
    if not version:
        raise CheckError("Could not establish latest Bot API release")
    return version.group(1), entry.group(1).strip()


def serverless_release(body: str) -> tuple[str, str, str]:
    if not body.lstrip().startswith("# Telegram Serverless"):
        raise CheckError("Serverless document title changed")
    header = re.search(r"^### Recent changes\s*$", body, re.M)
    if not header:
        raise CheckError("Serverless changelog not found")
    section = re.split(r"^### (?!#)", body[header.end():], maxsplit=1, flags=re.M)[0]
    entries = re.split(r"^#### ([^\r\n]+)\s*$", section, flags=re.M)
    for date, text in zip(entries[1::2], entries[2::2]):
        version = re.search(r"\bCLI\b[^\n]*?\bversion\s+(\d+\.\d+\.\d+)\b", text)
        if version:
            return version.group(1), date.strip(), entries[1].strip()
    raise CheckError("Could not establish current documented tgcloud CLI release")


def freshness(surface: str) -> dict:
    key = "changelog" if surface == "bot" else "serverless"
    body, url = fetch(DOCS[key])
    if surface == "bot":
        version, date = bot_release(body)
        latest_change = date
    else:
        version, date, latest_change = serverless_release(body)
    baseline_version, baseline_date = BASELINES[surface]
    return {
        "surface": surface, "version": version, "release_date": date,
        "latest_documentation_change": latest_change,
        "review_baseline": baseline_version, "review_baseline_date": baseline_date,
        "baseline_matches": version == baseline_version and latest_change == baseline_date,
        "source": url, "checked_at_utc": now(),
        "sha256": hashlib.sha256(body.encode()).hexdigest(),
        "evidence": "live_official_documentation",
    }


def lookup(kind: str, name: str) -> tuple[str, str]:
    if not IDENT.fullmatch(name):
        raise CheckError("Expected a single API method/type identifier")
    body, url = fetch(f"/bots/api/{kind}s/{name.lower()}.md")
    title = re.match(r"\s*# ([A-Za-z][A-Za-z0-9]*)\s*\n", body)
    if not title or title.group(1).lower() != name.lower():
        raise CheckError("Official definition title does not match; check manually")
    return body, url


def field_contract(body: str, kind: str) -> tuple[set[str], set[str]]:
    """Extract only an explicit, recognized official parameter/field table."""
    lines = body.splitlines()
    expected = ["parameter", "type", "required", "description"] if kind == "method" else [
        "field", "type", "description"]
    fields, required = set(), set()
    for i, line in enumerate(lines):
        columns = [cell.strip().lower() for cell in line.strip().strip("|").split("|")]
        if not line.lstrip().startswith("|") or columns != expected:
            continue
        for row in lines[i + 2:]:
            if not row.lstrip().startswith("|"):
                break
            parts = row.strip().strip("|").split("|")
            if len(parts) < len(expected):
                raise CheckError("Unrecognized official contract table row")
            name = parts[0].strip().strip("`*_")
            if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name in fields:
                raise CheckError("Unrecognized/duplicate field in official contract")
            fields.add(name)
            if kind == "method":
                flag = parts[2].strip().strip("*_").lower()
                if flag == "yes":
                    required.add(name)
                elif flag != "optional":
                    raise CheckError("Unrecognized required-field marker")
            elif not re.match(r"\s*\*Optional\*\.", parts[2]):
                required.add(name)
        if fields:
            return fields, required
    if kind == "method" and re.search(r"\bRequires no parameters\.", body, re.I):
        return set(), set()
    raise CheckError("No recognized concrete field table; check the official contract manually")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CheckError("JSON contains duplicate object keys")
        result[key] = value
    return result


def reject_constant(_):
    raise CheckError("Invalid JSON constant")


def read_json(path: Path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_JSON + 1)
    if len(raw) > MAX_JSON:
        raise CheckError("Local JSON exceeds read limit")
    try:
        return json.loads(raw, object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except (ValueError, UnicodeError, RecursionError):
        raise CheckError("Invalid local JSON") from None


def validate_payload(body: str, kind: str, payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise CheckError("Payload must be a JSON object")
    allowed, required = field_contract(body, kind)
    unknown = set(payload) - allowed
    missing = required - set(payload)
    # No payload values or arbitrary unknown keys are echoed.
    return {"unknown_field_count": len(unknown), "missing_required_fields": sorted(missing),
            "known_field_count": len(allowed), "valid_top_level": not unknown and not missing,
            "scope": "top-level table only; nested schemas, conditional requirements, types and runtime not validated"}


# Deliberately limited, reviewed semantic checks, not a second Bot API schema.
CHAT_ACTIONS = frozenset({
    "typing", "upload_photo", "record_video", "upload_video", "record_voice",
    "upload_voice", "upload_document", "choose_sticker", "find_location",
    "record_video_note", "upload_video_note",
})
DRAFTS = {"sendmessagedraft", "sendrichmessagedraft"}
RICH_FINALS = {"sendrichmessage", "editmessagetext", "editephemeralmessagetext",
               "inputrichmessagecontent"}
EPHEMERAL_SENDS = {
    "sendmessage", "sendrichmessage", "sendanimation", "sendaudio", "sendcontact",
    "senddocument", "sendlivephoto", "sendlocation", "sendphoto", "sendsticker",
    "sendvenue", "sendvideo", "sendvideonote", "sendvoice",
}
SEMANTIC_METHODS = DRAFTS | (RICH_FINALS - {"inputrichmessagecontent"}) | EPHEMERAL_SENDS | {
    "sendchataction", "sendwidget", "sendsharedwidget", "editmessagewidgetdata",
    "editsharedwidgetdata", "answerwidgetquery",
}
SEMANTIC_TYPES = {"inputrichmessage", "inputrichmessagecontent",
                  "ephemeralmessageparameters", "inputwidgetmessagecontent"}


def positive_int(value):
    return type(value) is int and value > 0


def nonempty_string(value):
    return isinstance(value, str) and bool(value)


def text_bytes(value):
    if not isinstance(value, str) or "\x00" in value:
        return None
    try:
        return value.encode("utf-8")
    except UnicodeError:
        return None


def widget_budget(html, chat_data="", public_data=""):
    """Measure exact UTF-8 bytes and zlib level 9 without executing HTML."""
    errors = set()
    sizes = {}
    raw = text_bytes(html)
    if raw is None:
        errors.add("widget_html_invalid_utf8_or_nul")
    else:
        sizes["html_bytes"] = len(raw)
        sizes["compressed_bytes"] = len(zlib.compress(raw, 9))
        if not 1 <= len(raw) <= 32768:
            errors.add("widget_html_size")
        if sizes["compressed_bytes"] > 4096:
            errors.add("widget_compressed_size")
    for field, value in (("chat_data", chat_data), ("public_data", public_data)):
        raw = text_bytes(value)
        if raw is None:
            errors.add("widget_" + field + "_invalid_utf8_or_nul")
        else:
            sizes[field + "_bytes"] = len(raw)
            if len(raw) > 1024:
                errors.add("widget_" + field + "_size")
    return sizes, errors


class WidgetProfile(HTMLParser):
    """Conservative static profile-1 lint; not a parser for CSS/JS or sanitizer."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.findings = set()
        self.context = None

    def css(self, value):
        value = re.sub(r"/\*.*?\*/", "", value, flags=re.S)
        checks = {
            "css_height_units": r"(?<![a-z])(?:\d*\.)?\d+\s*(?:[dls]?vh|[dls]?vb)\b",
            "css_scroll": r"\boverflow(?:-[xy])?\s*:\s*(?:auto|scroll)\b",
            "css_sticky": r"\bposition\s*:\s*sticky\b",
            "css_external_or_unsupported_rule": r"@(?:font-face|import|container|layer|property)\b",
        }
        for code, pattern in checks.items():
            if re.search(pattern, value, re.I):
                self.findings.add(code)
        for match in re.finditer(r"url\(\s*['\"]?([^)'\"]+)", value, re.I):
            if not match.group(1).strip().lower().startswith(("data:image/", "#")):
                self.findings.add("css_external_resource")

    def js(self, value):
        if re.search(r"\b(?:fetch|XMLHttpRequest|WebSocket|EventSource|RTCPeerConnection|sendBeacon|importScripts|Worker|BroadcastChannel)\s*\(", value):
            self.findings.add("js_network_api")
        if re.search(r"\b(?:alert|confirm|prompt|print)\s*\(|\bnavigator\s*\.\s*clipboard\b", value):
            self.findings.add("js_unsupported_dialog_or_clipboard")
        if re.search(r"\bTelegramWidget\s*\.\s*sendMessage\b", value):
            self.findings.add("js_unsupported_bridge")

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.context = tag
        if tag in {"iframe", "object", "embed", "input", "textarea", "select", "form"}:
            self.findings.add("unsupported_element")
        for key, value in attrs:
            if value is None:
                continue
            if key == "style":
                self.css(value)
            elif key.startswith("on"):
                self.js(value)
            elif key in {"src", "srcset", "poster", "href"}:
                url = value.strip().lower()
                # Clickable HTTPS anchors are native link interactions, not resource loads.
                if tag == "a" and key == "href":
                    if not url.startswith(("https://", "#")):
                        self.findings.add("unsupported_link")
                elif tag == "script" or not url.startswith(("data:image/", "#")):
                    self.findings.add("external_resource")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == self.context:
            self.context = None

    def handle_data(self, data):
        if self.context == "script":
            self.js(data)
        elif self.context == "style":
            self.css(data)


def widget_check(html, chat_data="", public_data="", strict=False):
    sizes, errors = widget_budget(html, chat_data, public_data)
    profile = WidgetProfile()
    if isinstance(html, str) and len(html) <= 32768:
        try:
            profile.feed(html)
            profile.close()
        except (ValueError, AssertionError, RecursionError):
            profile.findings.add("profile_parse_incomplete")
    return {**sizes, "errors": sorted(errors), "profile_findings": sorted(profile.findings),
            "valid": not errors and (not strict or not profile.findings),
            "scope": "UTF-8/zlib level 9 budget and heuristic profile-1 lint; not a sanitizer or client runtime"}


def walk_objects(value):
    # Iterative traversal avoids recursion in nested local payloads.
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            yield item
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)


def rich_errors(value, *, final=False, draft=False):
    errors = set()
    if not isinstance(value, dict):
        return {"rich_message_object"}
    representations = set(value) & {"html", "markdown", "blocks"}
    if len(representations) != 1:
        errors.add("rich_exactly_one_representation")
    for field in ("html", "markdown"):
        if field in value:
            raw = value[field]
            if not isinstance(raw, str):
                errors.add("rich_markup_string")
            elif final and re.search(r"<\s*/?\s*tg-thinking\b", raw, re.I):
                errors.add("rich_thinking_draft_only")
    if "blocks" in value:
        blocks = value["blocks"]
        if not isinstance(blocks, list) or not all(isinstance(b, dict) for b in blocks):
            errors.add("rich_blocks_array")
        elif len(blocks) > 500:
            errors.add("rich_block_limit")
    for item in walk_objects(value):
        if final and item.get("type") == "thinking":
            errors.add("rich_thinking_draft_only")
        if item.get("type") == "table" and isinstance(item.get("cells"), list):
            if any(isinstance(row, list) and len(row) > 20 for row in item["cells"]):
                errors.add("rich_table_column_limit")
        if draft:
            # Explicit InputMedia uploads/URL uploads, not normal hyperlinks or rich markup URLs.
            for field in ("media", "thumbnail", "cover"):
                media = item.get(field)
                if isinstance(media, str) and media.lower().startswith(("attach://", "http://", "https://")):
                    errors.add("rich_draft_explicit_media_upload")
    if "media" in value:
        media = value["media"]
        if not isinstance(media, list):
            errors.add("rich_media_array")
        elif len(media) > 50:
            errors.add("rich_media_limit")
    for field in ("is_rtl", "skip_entity_detection"):
        if field in value and type(value[field]) is not bool:
            errors.add("rich_boolean_field")
    return errors


def ephemeral_errors(value):
    if not isinstance(value, dict):
        return {"ephemeral_parameters_object"}
    errors = set()
    if "receiver_user_id" in value and not positive_int(value["receiver_user_id"]):
        errors.add("ephemeral_receiver_user_id")
    if "callback_query_id" in value and not nonempty_string(value["callback_query_id"]):
        errors.add("ephemeral_callback_query_id")
    if not ("receiver_user_id" in value or "callback_query_id" in value):
        errors.add("ephemeral_receiver_or_callback_required")
    if "replace_callback_query_message" in value:
        if type(value["replace_callback_query_message"]) is not bool:
            errors.add("ephemeral_replace_boolean")
        elif value["replace_callback_query_message"] and not nonempty_string(value.get("callback_query_id")):
            errors.add("ephemeral_replace_requires_callback")
    return errors


def semantic_checks(kind, name, payload, chat_type=None):
    if not isinstance(payload, dict):
        raise CheckError("Payload must be a JSON object")
    name = name.lower()
    supported = name in (SEMANTIC_METHODS if kind == "method" else SEMANTIC_TYPES)
    errors = set()
    if not supported:
        return {"semantic_supported": False, "semantic_errors": [], "valid_semantics": None}
    if name in DRAFTS:
        if not positive_int(payload.get("chat_id")) or chat_type not in (None, "private"):
            errors.add("draft_private_chat_id")
        if type(payload.get("draft_id")) is not int or payload["draft_id"] == 0:
            errors.add("draft_nonzero_id")
        for field in ("can_stop", "keep_on_stop"):
            if field in payload and type(payload[field]) is not bool:
                errors.add("draft_stop_boolean")
        if "business_connection_id" in payload:
            errors.add("draft_no_business_connection")
        if name == "sendmessagedraft" and "text" in payload:
            value = payload["text"]
            if not isinstance(value, str) or ("parse_mode" not in payload and len(value) > 4096):
                errors.add("draft_text_type_or_length")
        if "parse_mode" in payload and "entities" in payload:
            errors.add("draft_parse_mode_or_entities")
    if name == "sendchataction":
        chat = payload.get("chat_id")
        if not ((type(chat) is int and chat != 0) or
                (isinstance(chat, str) and re.fullmatch(r"@[A-Za-z0-9_]+", chat))):
            errors.add("action_chat_id")
        if chat_type in {"channel", "channel_direct_messages"} or "direct_messages_topic_id" in payload:
            errors.add("action_chat_type_unsupported")
        action = payload.get("action")
        if not isinstance(action, str) or action not in CHAT_ACTIONS:
            errors.add("action_unknown")
        if "business_connection_id" in payload and not nonempty_string(payload["business_connection_id"]):
            errors.add("action_business_connection_id")
    if name in DRAFTS | {"sendchataction"} and "message_thread_id" in payload:
        if not positive_int(payload["message_thread_id"]) or chat_type == "group":
            errors.add("message_thread_id")
    if name in {"editmessagetext", "editephemeralmessagetext"}:
        if name == "editmessagetext" and not nonempty_string(payload.get("inline_message_id")):
            if "chat_id" not in payload or not positive_int(payload.get("message_id")):
                errors.add("edit_message_target_required")
    if name == "inputrichmessage":
        errors |= rich_errors(payload)
    if name in RICH_FINALS | {"sendrichmessagedraft"}:
        if "rich_message" in payload or name in {"sendrichmessage", "sendrichmessagedraft", "inputrichmessagecontent"}:
            errors |= rich_errors(payload.get("rich_message"), final=name in RICH_FINALS,
                                  draft=name == "sendrichmessagedraft")
            if set(payload) & {"parse_mode", "entities", "text"}:
                errors.add("rich_regular_format_conflict")
        elif name in {"editmessagetext", "editephemeralmessagetext"} and not nonempty_string(payload.get("text")):
            errors.add("edit_text_or_rich_required")
    if name == "ephemeralmessageparameters":
        errors |= ephemeral_errors(payload)
    if name in EPHEMERAL_SENDS:
        ephemeral = payload.get("ephemeral_message_parameters")
        if "ephemeral_message_parameters" in payload:
            errors |= ephemeral_errors(ephemeral)
        callback_only = (isinstance(ephemeral, dict) and
                         nonempty_string(ephemeral.get("callback_query_id")) and
                         "receiver_user_id" not in ephemeral)
        if not callback_only and "chat_id" not in payload:
            errors.add("send_chat_id_required")
        if callback_only and chat_type == "channel_direct_messages":
            errors.add("ephemeral_callback_chat_unsupported")
        if name == "sendmessage" and not nonempty_string(payload.get("text")):
            errors.add("send_text_required")
    if name == "sendwidget" and "chat_id" not in payload:
        errors.add("send_chat_id_required")
    if name in {"sendwidget", "inputwidgetmessagecontent"}:
        _, problems = widget_budget(payload.get("html"), payload.get("chat_data", ""),
                                    payload.get("public_data", ""))
        errors |= problems
    if name in {"sendsharedwidget", "editmessagewidgetdata", "editsharedwidgetdata", "answerwidgetquery"}:
        for field in ("chat_data", "public_data", "data"):
            if field in payload:
                raw = text_bytes(payload[field])
                if raw is None or len(raw) > 1024:
                    errors.add("widget_" + field + "_invalid_or_oversize")
    return {"semantic_supported": True, "semantic_errors": sorted(errors),
            "valid_semantics": not errors}


def read_widget_file(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_JSON + 1)
    if len(raw) > MAX_JSON:
        raise CheckError("Local widget input exceeds read limit")
    try:
        return raw.decode("utf-8")
    except UnicodeError:
        raise CheckError("Local widget input is not valid UTF-8") from None


def version_value(value):
    if isinstance(value, str) and re.fullmatch(r"(?=.{1,64}\Z)(?=.*\d)[0-9.^~<>=+*| ,vV-]+(?:[a-zA-Z][a-zA-Z0-9.-]*)?", value):
        return value
    return "nonstandard spec; inspect locally"


def inspect_project(root: Path) -> dict:
    if not root.is_dir():
        raise CheckError("Project directory not found")
    result = {"node": {}, "python_current_interpreter": {},
              "python_runtime": ".".join(map(str, sys.version_info[:3])),
              "manifests": [f for f in ("package.json", "package-lock.json", "pnpm-lock.yaml",
                  "yarn.lock", "bun.lock", "pyproject.toml", "uv.lock", "requirements.txt",
                  "poetry.lock", "go.mod", "Cargo.toml", "composer.json",
                  "tgcloud.jsonc", "tgcloud.json", "docs/tgcloud-sdk.md") if (root / f).is_file()]}
    manifest = read_json(root / "package.json") if (root / "package.json").is_file() else {}
    if not isinstance(manifest, dict):
        raise CheckError("package.json is not an object")
    for pkg in NODE_PACKAGES:
        declared = next((manifest[group][pkg] for group in
                         ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies")
                         if isinstance(manifest.get(group), dict) and pkg in manifest[group]), None)
        installed = root / "node_modules" / pkg / "package.json"
        if declared is not None or installed.is_file():
            entry = {"declared": version_value(declared) if declared is not None else None,
                     "installed": None}
            if installed.is_file():
                metadata = read_json(installed)
                if isinstance(metadata, dict):
                    entry["installed"] = version_value(metadata.get("version"))
            result["node"][pkg] = entry
    for pkg in PYTHON_PACKAGES:
        try:
            result["python_current_interpreter"][pkg] = version_value(importlib.metadata.version(pkg))
        except importlib.metadata.PackageNotFoundError:
            pass
    result["scope"] = ("Metadata only; workspace/lockfile resolution and wrapper symbols require "
                       "manual evidence. Run with the project's Python interpreter.")
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="query live official release documentation")
    check.add_argument("--surface", choices=("bot", "serverless", "all"), default="all")
    check.add_argument("--strict-baseline", action="store_true", help="exit 3 on version or documented release-date drift")
    for command in ("lookup", "validate"):
        p = sub.add_parser(command)
        p.add_argument("kind", choices=("method", "type"))
        p.add_argument("name")
        if command == "validate":
            p.add_argument("--payload", type=Path, required=True)
            p.add_argument("--offline", action="store_true", help="reviewed semantic checks only, no live table")
            p.add_argument("--chat-type", choices=("private", "group", "supergroup", "channel",
                                                   "channel_direct_messages"), help="known target chat context")
    doc = sub.add_parser("doc")
    doc.add_argument("topic", choices=tuple(DOCS))
    widget = sub.add_parser("widget-check", help="local UTF-8/zlib budget and heuristic profile lint")
    widget.add_argument("--html", type=Path, required=True)
    widget.add_argument("--chat-data", type=Path, help="file containing exact state string")
    widget.add_argument("--public-data", type=Path, help="file containing exact public state string")
    widget.add_argument("--strict-profile", action="store_true")
    project = sub.add_parser("project")
    project.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            surfaces = ("bot", "serverless") if args.surface == "all" else (args.surface,)
            results = []
            failed = False
            for surface in surfaces:
                try:
                    results.append(freshness(surface))
                except CheckError as error:
                    failed = True
                    results.append({"surface": surface, "evidence": "unverified", "error": str(error)})
            print(json.dumps(results, indent=2))
            if failed:
                return 2
            return 3 if args.strict_baseline and any(not item["baseline_matches"] for item in results) else 0
        if args.command == "project":
            print(json.dumps(inspect_project(args.root), indent=2))
            return 0
        if args.command == "widget-check":
            result = widget_check(read_widget_file(args.html),
                                  read_widget_file(args.chat_data) if args.chat_data else "",
                                  read_widget_file(args.public_data) if args.public_data else "",
                                  strict=args.strict_profile)
            print(json.dumps(result, indent=2))
            return 0 if result["valid"] else 1
        if args.command == "validate":
            if not IDENT.fullmatch(args.name):
                raise CheckError("Expected a single API method/type identifier")
            payload = read_json(args.payload)
            semantic = semantic_checks(args.kind, args.name, payload, args.chat_type)
            if args.offline:
                if not semantic["semantic_supported"]:
                    raise CheckError("No reviewed offline semantic checks for this method/type")
                result = {"valid_top_level": None, "evidence": "offline_reviewed_semantics",
                          "review_baseline": BASELINES["bot"][0],
                          "scope": "selected static constraints only; live field table and runtime not validated"}
            else:
                body, url = lookup(args.kind, args.name)
                result = validate_payload(body, args.kind, payload)
                result.update(source=url, checked_at_utc=now(), evidence="live_official_field_table",
                              scope="live top-level field table plus selected reviewed semantic checks; not full schema/runtime")
            result.update(semantic)
            print(json.dumps(result, indent=2))
            return 1 if result["valid_top_level"] is False or result["valid_semantics"] is False else 0
        if args.command == "doc":
            body, url = fetch(DOCS[args.topic])
        else:
            body, url = lookup(args.kind, args.name)
        print(f"Source: {url}\nChecked: {now()}\n\n{body}")
        return 0
    except (CheckError, OSError) as error:
        # Avoid paths or values from arbitrary local inputs in diagnostics.
        print(f"Verification incomplete: {error if isinstance(error, CheckError) else 'local read failed'}",
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
