#!/usr/bin/env python3
"""Read-only Telegram docs freshness, contract and local SDK metadata checks."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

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
    except (ValueError, UnicodeError):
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
    doc = sub.add_parser("doc")
    doc.add_argument("topic", choices=tuple(DOCS))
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
        if args.command == "doc":
            body, url = fetch(DOCS[args.topic])
        else:
            body, url = lookup(args.kind, args.name)
        if args.command == "validate":
            result = validate_payload(body, args.kind, read_json(args.payload))
            result.update(source=url, checked_at_utc=now())
            print(json.dumps(result, indent=2))
            return 0 if result["valid_top_level"] else 1
        print(f"Source: {url}\nChecked: {now()}\n\n{body}")
        return 0
    except (CheckError, OSError) as error:
        # Avoid paths or values from arbitrary local inputs in diagnostics.
        print(f"Verification incomplete: {error if isinstance(error, CheckError) else 'local read failed'}",
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
