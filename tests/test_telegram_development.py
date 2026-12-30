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


class ModernMessagingTests(unittest.TestCase):
    def assert_semantics(self, name, payload, expected=(), kind="method", chat_type=None):
        result = tg.semantic_checks(kind, name, payload, chat_type)
        self.assertTrue(result["semantic_supported"])
        self.assertEqual(set(result["semantic_errors"]), set(expected))
        self.assertEqual(result["valid_semantics"], not expected)

    def test_all_chat_actions(self):
        for action in tg.CHAT_ACTIONS:
            with self.subTest(action=action):
                self.assert_semantics("sendChatAction", {"chat_id": 1, "action": action})

    def test_action_invalid_action_and_boolean_id(self):
        self.assert_semantics("sendChatAction", {"chat_id": True, "action": ["typing"]},
                              {"action_chat_id", "action_unknown"})

    def test_action_business_and_topic(self):
        self.assert_semantics("sendChatAction", {"chat_id": -123, "action": "upload_document",
                              "business_connection_id": "example", "message_thread_id": 1},
                              chat_type="supergroup")

    def test_action_does_not_infer_channel_from_negative_id(self):
        for context in ("group", "supergroup", None):
            self.assert_semantics("sendChatAction", {"chat_id": -123, "action": "typing"},
                                  chat_type=context)
        for context in ("channel", "channel_direct_messages"):
            self.assert_semantics("sendChatAction", {"chat_id": -123, "action": "typing"},
                                  {"action_chat_type_unsupported"}, chat_type=context)

    def test_action_username_and_private_topic(self):
        self.assert_semantics("sendChatAction", {"chat_id": "@example_bot", "action": "typing",
                              "message_thread_id": 8}, chat_type="private")

    def test_empty_text_and_optional_draft_text(self):
        for text in ({}, {"text": ""}, {"text": "a" * 4096}):
            self.assert_semantics("sendMessageDraft", {"chat_id": 1, "draft_id": 8, **text,
                                                      "can_stop": True, "keep_on_stop": False})

    def test_draft_integer_private_id_and_nonzero_id(self):
        for chat in (-1, 0, True, "@example_bot", "1"):
            self.assert_semantics("sendMessageDraft", {"chat_id": chat, "draft_id": 0},
                                  {"draft_private_chat_id", "draft_nonzero_id"})
        self.assert_semantics("sendMessageDraft", {"chat_id": 1, "draft_id": True},
                              {"draft_nonzero_id"})
        self.assert_semantics("sendMessageDraft", {"chat_id": 1, "draft_id": -1})

    def test_draft_group_business_and_thread(self):
        self.assert_semantics("sendMessageDraft", {"chat_id": 1, "draft_id": 1,
                              "business_connection_id": "example", "message_thread_id": False},
                              {"draft_private_chat_id", "draft_no_business_connection", "message_thread_id"},
                              chat_type="supergroup")

    def test_draft_text_type_length_modes(self):
        self.assert_semantics("sendMessageDraft", {"chat_id": 1, "draft_id": 2, "text": "a" * 4097},
                              {"draft_text_type_or_length"})
        self.assert_semantics("sendMessageDraft", {"chat_id": 1, "draft_id": 2, "text": 1},
                              {"draft_text_type_or_length"})
        self.assert_semantics("sendMessageDraft", {"chat_id": 1, "draft_id": 2, "text": "hello",
                              "parse_mode": "HTML", "entities": [], "can_stop": 1},
                              {"draft_parse_mode_or_entities", "draft_stop_boolean"})

    def test_rich_representation_and_types(self):
        for payload in ({}, {"html": "x", "markdown": "y"}):
            self.assert_semantics("InputRichMessage", payload, {"rich_exactly_one_representation"}, kind="type")
        self.assert_semantics("InputRichMessage", {"html": False}, {"rich_markup_string"}, kind="type")
        self.assert_semantics("InputRichMessage", {"blocks": ["not a block"]}, {"rich_blocks_array"}, kind="type")
        self.assert_semantics("InputRichMessage", {"markdown": "# Example", "is_rtl": True}, kind="type")

    def test_rich_final_rejects_thinking_in_any_representation(self):
        for rich in ({"markdown": "<tg-thinking>Example</tg-thinking>"},
                     {"html": "<TG-THINKING>Example</TG-THINKING>"},
                     {"blocks": [{"type": "details", "blocks": [{"type": "thinking", "text": "example"}]}]}):
            self.assert_semantics("sendRichMessage", {"chat_id": 1, "rich_message": rich},
                                  {"rich_thinking_draft_only"})
            self.assert_semantics("sendRichMessageDraft", {"chat_id": 1, "draft_id": 1, "rich_message": rich})
            self.assert_semantics("InputRichMessageContent", {"rich_message": rich},
                                  {"rich_thinking_draft_only"}, kind="type")

    def test_rich_edit_and_final(self):
        rich = {"markdown": "# Example"}
        self.assert_semantics("editMessageText", {"chat_id": 1, "message_id": 1, "rich_message": rich})
        self.assert_semantics("editMessageText", {"inline_message_id": "example", "rich_message": rich})
        self.assert_semantics("editMessageText", {"rich_message": rich}, {"edit_message_target_required"})
        self.assert_semantics("sendRichMessage", {"chat_id": 1, "rich_message": rich, "parse_mode": "HTML"},
                              {"rich_regular_format_conflict"})

    def test_rich_draft_explicit_media_upload(self):
        for value in ("attach://example", "https://example.invalid/example.png"):
            rich = {"markdown": "![Example](tg://photo?id=photo)", "media": [
                {"id": "photo", "media": {"type": "photo", "media": value}}]}
            self.assert_semantics("sendRichMessageDraft", {"chat_id": 1, "draft_id": 1, "rich_message": rich},
                                  {"rich_draft_explicit_media_upload"})
        self.assert_semantics("sendRichMessageDraft", {"chat_id": 1, "draft_id": 1,
                              "rich_message": {"markdown": "[Example](https://example.invalid)"}})

    def test_rich_structural_bounds(self):
        self.assert_semantics("InputRichMessage", {"blocks": [{"type": "paragraph"}] * 501},
                              {"rich_block_limit"}, kind="type")
        self.assert_semantics("InputRichMessage", {"blocks": [{"type": "table", "cells": [[{}] * 21]}]},
                              {"rich_table_column_limit"}, kind="type")

    def test_ephemeral_callback_replacement_without_chat_id(self):
        payload = {"ephemeral_message_parameters": {"callback_query_id": "example",
                   "replace_callback_query_message": True}, "rich_message": {"markdown": "Example"}}
        self.assert_semantics("sendRichMessage", payload, chat_type="supergroup")
        self.assert_semantics("sendRichMessage", payload, {"ephemeral_callback_chat_unsupported"},
                              chat_type="channel_direct_messages")

    def test_ephemeral_targeted_and_invalid(self):
        self.assert_semantics("sendMessage", {"chat_id": -123, "text": "Example",
                              "ephemeral_message_parameters": {"receiver_user_id": 1}})
        self.assert_semantics("sendMessage", {"text": "Example", "ephemeral_message_parameters": {"receiver_user_id": 1}},
                              {"send_chat_id_required"})
        self.assert_semantics("EphemeralMessageParameters", {"replace_callback_query_message": True},
                              {"ephemeral_receiver_or_callback_required", "ephemeral_replace_requires_callback"}, kind="type")

    def test_offline_cli_no_network_or_payload_echo(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "payload.json"
            p.write_text(json.dumps({"chat_id": -123, "action": "private-value-example"}))
            with patch.object(tg, "fetch") as fetch, contextlib.redirect_stdout(io.StringIO()) as out:
                code = tg.main(["validate", "method", "sendChatAction", "--offline", "--payload", str(p)])
            self.assertEqual(code, 1)
            fetch.assert_not_called()
            self.assertNotIn("private-value-example", out.getvalue())
            self.assertIsNone(json.loads(out.getvalue())["valid_top_level"])

    def test_live_cli_combines_table_and_semantics(self):
        doc = "# sendChatAction\n|Parameter|Type|Required|Description|\n|---|---|---|---|\n|chat_id|Integer|Yes|Example|\n|action|String|Yes|Example|"
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "payload.json"
            p.write_text('{"chat_id":1,"action":"unknown"}')
            with patch.object(tg, "fetch", return_value=(doc, "official")), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(tg.main(["validate", "method", "sendChatAction", "--payload", str(p)]), 1)
            result = json.loads(out.getvalue())
            self.assertTrue(result["valid_top_level"])
            self.assertFalse(result["valid_semantics"])

    def test_offline_unsupported_is_incomplete(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "payload.json"
            p.write_text("{}")
            with patch.object(tg, "fetch") as fetch, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(tg.main(["validate", "method", "getMe", "--offline", "--payload", str(p)]), 2)
            fetch.assert_not_called()


class WidgetBudgetTests(unittest.TestCase):
    def test_exact_utf8_and_zlib_budget(self):
        import zlib
        html = "<p>Example 🔔</p>"
        result = tg.widget_check(html, chat_data="я" * 512, public_data="x" * 1024, strict=True)
        self.assertTrue(result["valid"])
        self.assertEqual(result["html_bytes"], len(html.encode("utf-8")))
        self.assertEqual(result["compressed_bytes"], len(zlib.compress(html.encode("utf-8"), 9)))
        self.assertEqual(result["chat_data_bytes"], 1024)

    def test_compressed_limit_independent_of_raw_size(self):
        import base64
        import random
        html = base64.b64encode(random.Random(5).randbytes(6000)).decode()
        result = tg.widget_check(html)
        self.assertLess(result["html_bytes"], 32768)
        self.assertIn("widget_compressed_size", result["errors"])

    def test_raw_limits_and_invalid_unicode(self):
        for value, code in (("", "widget_html_size"), ("x" * 32769, "widget_html_size"),
                            ("\x00", "widget_html_invalid_utf8_or_nul"),
                            ("\ud800", "widget_html_invalid_utf8_or_nul")):
            self.assertIn(code, tg.widget_check(value)["errors"])
        self.assertTrue(tg.widget_check("x" * 32768)["valid"])
        self.assertIn("widget_chat_data_size", tg.widget_check("<p>x</p>", chat_data="я" * 513)["errors"])

    def test_profile_lint_warns_and_strict_fails(self):
        html = """<style>p{height:10vh;overflow:scroll;position:sticky}@font-face{}</style>
<script src="https://example.invalid/script"></script>
<script>fetch('https://example.invalid');</script><input>"""
        result = tg.widget_check(html)
        self.assertTrue(result["valid"])
        self.assertEqual(set(result["profile_findings"]), {"css_height_units", "css_scroll", "css_sticky",
                         "css_external_or_unsupported_rule", "external_resource", "js_network_api",
                         "unsupported_element"})
        self.assertFalse(tg.widget_check(html, strict=True)["valid"])

    def test_profile_native_links_and_inline_images(self):
        html = '<a href="https://example.invalid">Example</a><img src="data:image/png;base64,abc"><p style="width: 50vw">Example</p>'
        self.assertTrue(tg.widget_check(html, strict=True)["valid"])

    def test_widget_method_semantics(self):
        result = tg.semantic_checks("method", "sendWidget", {"chat_id": 1, "html": "<p>x</p>", "public_data": "x" * 1025})
        self.assertEqual(result["semantic_errors"], ["widget_public_data_size"])

    def test_widget_cli_private_values_not_printed(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            html = root / "widget.html"
            state = root / "state.txt"
            html.write_text("<p>synthetic-content-example</p>", encoding="utf-8")
            state.write_text("synthetic-state-example", encoding="utf-8")
            with patch.object(tg, "fetch") as fetch, contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(tg.main(["widget-check", "--html", str(html), "--chat-data",
                                         str(state), "--strict-profile"]), 0)
            fetch.assert_not_called()
            self.assertNotIn("synthetic-", out.getvalue())
            self.assertTrue(json.loads(out.getvalue())["valid"])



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
