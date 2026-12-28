"""Offline regression tests for the standalone Telegram development skill."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/telegram-development"
SPEC = importlib.util.spec_from_file_location("tg_api", SKILL / "scripts/tg_api.py")
tg = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tg)

CHANGELOG = """# Bot API changelog

### Recent changes
### 2026
#### November 22, 2026

**Bot API 10.5**

- Synthetic release.
#### November 9, 2026
**Bot API 10.4**
"""
SERVERLESS = """# Telegram Serverless
### Recent changes
#### December 8, 2026
- Updated the [CLI](#cli) to version 0.3.0.
#### October 6, 2026
- Updated the CLI to version 0.2.0.
### Getting started
"""
METHOD = """# sendExample

|Parameter|Type|Required|Description|
|-----------|
|chat_id|Integer|Optional|Required in some contexts|
|text|String|Yes|Example field|
|reply_markup|Object|Optional|Another field|
"""
TYPE = """# InputExample

|Field|Type|Description|
|-----------|
|payload|String|Required data|
|is_rtl|Boolean|*Optional*. Example flag|
"""


class ReleaseTests(unittest.TestCase):
    def test_latest_bot(self):
        self.assertEqual(tg.bot_release(CHANGELOG), ("10.5", "November 22, 2026"))

    def test_future_version(self):
        self.assertEqual(tg.bot_release(CHANGELOG.replace("10.5", "11.2"))[0], "11.2")

    def test_future_unrecognized_release_is_not_skipped(self):
        with self.assertRaises(tg.CheckError):
            tg.bot_release(CHANGELOG.replace("**Bot API 10.5**", "new format"))

    def test_invalid_doc_fails_closed(self):
        with self.assertRaises(tg.CheckError):
            tg.bot_release("# Error\n**Bot API 10.5**")

    def test_serverless(self):
        self.assertEqual(tg.serverless_release(SERVERLESS),
                         ("0.3.0", "December 8, 2026", "December 8, 2026"))

    def test_serverless_recent_non_cli_change(self):
        doc = SERVERLESS.replace("#### December 8", "#### December 20, 2026\n- Other change.\n#### December 8")
        self.assertEqual(tg.serverless_release(doc),
                         ("0.3.0", "December 8, 2026", "December 20, 2026"))

    def test_serverless_missing_recent_changes(self):
        with self.assertRaises(tg.CheckError):
            tg.serverless_release(SERVERLESS.replace("Recent changes", "Other"))

    def test_strict_baseline_drift(self):
        with patch.object(tg, "fetch", return_value=(CHANGELOG.replace("10.5", "11.0"), "official")), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tg.main(["check", "--surface", "bot", "--strict-baseline"]), 3)
        result = json.loads(out.getvalue())[0]
        self.assertFalse(result["baseline_matches"])
        self.assertEqual(result["evidence"], "live_official_documentation")

    def test_unavailable_never_claims_freshness(self):
        with patch.object(tg, "fetch", side_effect=tg.CheckError("unavailable")), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tg.main(["check", "--surface", "bot"]), 2)
        self.assertEqual(json.loads(out.getvalue())[0]["evidence"], "unverified")


class ContractTests(unittest.TestCase):
    def test_method_fields(self):
        self.assertEqual(tg.field_contract(METHOD, "method"),
                         ({"chat_id", "text", "reply_markup"}, {"text"}))

    def test_type_fields(self):
        self.assertEqual(tg.field_contract(TYPE, "type"),
                         ({"payload", "is_rtl"}, {"payload"}))

    def test_no_parameters(self):
        self.assertEqual(tg.field_contract("# Example\nRequires no parameters.", "method"),
                         (set(), set()))

    def test_union_is_not_a_validated_schema(self):
        with self.assertRaises(tg.CheckError):
            tg.field_contract("# Example\nThis object can be one of several types.", "type")

    def test_unknown_required_marker(self):
        with self.assertRaises(tg.CheckError):
            tg.field_contract(METHOD.replace("|Yes|", "|Maybe|"), "method")

    def test_invalid_field_or_duplicate(self):
        with self.assertRaises(tg.CheckError):
            tg.field_contract(METHOD + "|text|String|Yes|duplicate|\n", "method")

    def test_validation_only_top_level(self):
        result = tg.validate_payload(METHOD, "method", {"text": "synthetic"})
        self.assertTrue(result["valid_top_level"])
        self.assertIn("nested schemas", result["scope"])

    def test_invalid_payload_does_not_echo_values(self):
        result = tg.validate_payload(METHOD, "method", {"private": "synthetic-secret"})
        self.assertFalse(result["valid_top_level"])
        self.assertEqual(result["unknown_field_count"], 1)
        self.assertEqual(result["missing_required_fields"], ["text"])
        self.assertNotIn("synthetic-secret", json.dumps(result))

    def test_lookup_validates_title(self):
        with patch.object(tg, "fetch", return_value=(METHOD, "official")):
            self.assertEqual(tg.lookup("method", "sendExample")[0], METHOD)
            with self.assertRaises(tg.CheckError):
                tg.lookup("method", "sendUnknown")

    def test_invalid_ident_never_fetches(self):
        with patch.object(tg, "fetch") as fetch:
            with self.assertRaises(tg.CheckError):
                tg.lookup("method", "../../example")
            fetch.assert_not_called()

    def test_reject_duplicate_and_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "payload.json"
            for value in ('{"x":1,"x":2}', '{"x":NaN}'):
                p.write_text(value)
                with self.assertRaises(tg.CheckError):
                    tg.read_json(p)

    def test_reject_non_object(self):
        with self.assertRaises(tg.CheckError):
            tg.validate_payload(METHOD, "method", [])


class SecurityAndProjectTests(unittest.TestCase):
    def test_urls_restricted_to_official_https(self):
        self.assertTrue(tg.safe_url("https://core.telegram.org/bots/api.md"))
        for url in (
            "https://example.invalid/bots/api.md",
            "http://core.telegram.org/bots/api.md",
            "https://core.telegram.org@example.invalid/bots/api.md",
            "https://core.telegram.org/bots/../private",
            "https://core.telegram.org/bots/%2e%2e/private",
            "https://core.telegram.org/bots/api.md?token=example",
            "https://api.telegram.org/bot123/token",
        ):
            self.assertFalse(tg.safe_url(url), url)

    def test_project_declared_and_installed_versions_distinct(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "package.json").write_text(json.dumps({"dependencies": {"grammy": "^1.40.0", "@tgcloud/cli": "https://example.invalid/private"}}))
            meta = root / "node_modules/grammy/package.json"
            meta.parent.mkdir(parents=True)
            meta.write_text('{"version":"1.39.0"}')
            with patch.object(tg.importlib.metadata, "version", side_effect=tg.importlib.metadata.PackageNotFoundError):
                result = tg.inspect_project(root)
            self.assertEqual(result["node"]["grammy"], {"declared": "^1.40.0", "installed": "1.39.0"})
            self.assertIsNone(result["node"]["@tgcloud/cli"]["installed"])
            self.assertNotIn("example.invalid", json.dumps(result))

    def test_reference_links_exist(self):
        import re
        text = (SKILL / "SKILL.md").read_text()
        paths = re.findall(r"\]\((references/[^)]+)\)", text)
        self.assertEqual(len(paths), 8)
        self.assertTrue(all((SKILL / name).is_file() for name in paths))


if __name__ == "__main__":
    unittest.main()
