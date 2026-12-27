"""Portable profiles: offline staging and real temporary-directory installation."""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("installer", ROOT / "install-agent-stack.py")
stack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stack)


def skill(path, name):
    path.mkdir(parents=True, exist_ok=True)
    (path / "SKILL.md").write_text(f"---\nname: {name}\ndescription: Synthetic fixture\n---\n", encoding="utf-8")
    return path


class PlanTests(unittest.TestCase):
    def test_embedded_catalog_order_is_case_sensitive_posix_order(self):
        for bundle in (stack.TELEGRAM_SKILL, stack.HOMELAB_SKILL):
            self.assertEqual(list(bundle), sorted(bundle))
            self.assertEqual(next(iter(bundle)), "SKILL.md")

    def test_minimal_default_and_legacy_audit(self):
        self.assertEqual(stack.resolve_profiles(None, {}), ("minimal",))
        self.assertEqual(stack.resolve_profiles(None, {"skills": {"old": {}}}), ("minimal",))
        self.assertEqual(stack.resolve_profiles(None, {"skills": {"telegram-development": {}}}), ("telegram",))
        self.assertEqual(stack.resolve_profiles(None, {"profiles": ["core", "bash"]}), ("bash", "core"))

    def test_profiles_union_and_no_duplicate_roles(self):
        profiles = stack.resolve_profiles(["web", "telegram", "web"], {})
        self.assertEqual(profiles, ("telegram", "web"))
        plan = stack.profile_plan(profiles)
        self.assertEqual(plan["npm"], ["agent-browser"])
        self.assertIn("telegram-development", plan["skills_or_reference_packs"])
        self.assertNotIn("homelab-infrastructure", plan["skills_or_reference_packs"])
        all_plan = stack.profile_plan(stack.resolve_profiles(["all"], {}))
        self.assertEqual(len(all_plan["skills_or_reference_packs"]), sum(len(p["skills"]) for p in stack.PROFILES.values()))

    def test_bash_and_telegram_no_node_or_browser(self):
        for profile in ("bash", "telegram", "homelab", "python"):
            plan = stack.profile_plan(stack.resolve_profiles([profile], {}))
            self.assertEqual(plan["npm"], [], profile)
            self.assertNotIn("agent-browser", plan["skills_or_reference_packs"])
        self.assertIn("shellcheck", stack.profile_plan(("core", "bash"))["system"])

    def test_catalog_matches_profile_inventory(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in (*stack.PROFILES, "all"):
            self.assertIn(f"| **{name}** |", readme)
        for profile in stack.PROFILES.values():
            for name in profile["skills"]:
                self.assertIn(name, readme)

    def test_python_plan_read_only_and_invalid_export_options(self):
        with tempfile.TemporaryDirectory() as td:
            export = Path(td) / "uncreated"
            cmd = [sys.executable, str(ROOT / "install-agent-stack.py"), "--export-dir", str(export), "--profile", "bash"]
            raw = subprocess.check_output(cmd + ["--plan"], text=True)
            self.assertEqual(json.loads(raw), stack.plan_report(("bash",)))
            result = subprocess.run(cmd + ["--with-tools"], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(export.exists())

    def test_unselected_tools_never_install(self):
        with patch.object(stack.args, "with_tools", False), patch.object(stack.shutil, "which", return_value="/synthetic/git"), patch.object(stack, "run") as run:
            stack.ensure_tools(("core", "bash"))
        run.assert_not_called()


class ConfigCompatibilityTests(unittest.TestCase):
    def run_installer(self, home, *args):
        env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                   CODEX_HOME=str(home / ".codex"), PYTHONUTF8="1")
        return subprocess.run([sys.executable, str(ROOT / "install-agent-stack.py"), *args],
                              env=env, text=True, encoding="utf-8", capture_output=True,
                              timeout=30, check=False)

    def test_check_accepts_empty_whitespace_and_utf8_bom_configs_read_only(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            fixtures = {
                ".gemini/config/mcp_config.json": b"",
                ".gemini/antigravity-cli/mcp_config.json": b" \r\n\t",
                ".local/share/universal-agent-stack/manifest.json": b"\xef\xbb\xbf \n",
                ".codex/config.toml": b"\xef\xbb\xbf# UTF-8 BOM\n",
            }
            for name, contents in fixtures.items():
                path = home / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(contents)
            result = self.run_installer(home, "--check")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Profiles: minimal", result.stdout)
            self.assertEqual({p.relative_to(home).as_posix(): p.read_bytes()
                              for p in home.rglob("*") if p.is_file()}, fixtures)

    def test_default_and_bundled_profiles_install_offline_without_git_or_tools(self):
        for profile in (None, "telegram", "homelab"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as td:
                home = Path(td)
                root = home / ".local/share/universal-agent-stack"
                env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                           CODEX_HOME=str(home / ".codex"), PATH="", PYTHONUTF8="1")
                cmd = [sys.executable, str(ROOT / "install-agent-stack.py")]
                if profile: cmd.extend(["--profile", profile])
                for _ in range(2):
                    result = subprocess.run(cmd, env=env, text=True, encoding="utf-8", capture_output=True, timeout=30)
                    self.assertEqual(result.returncode, 0, result.stderr)
                state = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
                selected = profile or "minimal"
                self.assertEqual(state["profiles"], [selected])
                self.assertEqual(set(state["skills"]), set(stack.PROFILES[selected]["skills"]))
                self.assertEqual(state["git"], {})
                self.assertEqual(state["npm"], {})
                self.assertFalse((root / "tools").exists())
                self.assertFalse((home / ".local/bin").exists())
                self.assertIn("already match", result.stdout)

    def test_audit_missing_cli_is_optional_not_warning(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            env = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                       CODEX_HOME=str(home / ".codex"), PATH="", PYTHONUTF8="1")
            result = subprocess.run([sys.executable, str(ROOT / "install-agent-stack.py"), "--profile", "bash", "--check"],
                                    env=env, text=True, encoding="utf-8", capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Optional CLI not on PATH (NOT an install requirement):", result.stdout)
            self.assertIn("shellcheck", result.stdout)
            self.assertNotIn("ffmpeg", result.stdout)
            self.assertNotIn("WARNING: Executable", result.stdout)
            self.assertFalse(any(home.iterdir()))

    def test_legacy_default_does_not_change_or_download_components(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            root = home / ".local/share/universal-agent-stack"
            root.mkdir(parents=True)
            manifest = root / "manifest.json"
            old = {"schema": 4, "skills": {"telegram-development": {"sha256": "0" * 64}}}
            original = json.dumps(old).encode()
            manifest.write_bytes(original)
            result = self.run_installer(home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Legacy installation left unchanged", result.stdout)
            self.assertEqual(manifest.read_bytes(), original)
            self.assertFalse((home / ".agents").exists())
            self.assertFalse((root / "tools").exists())

    def test_invalid_nonempty_config_reports_exact_path_and_stops_before_writes(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            path = home / ".gemini/config/mcp_config.json"
            path.parent.mkdir(parents=True)
            for contents in (b'{"mcpServers":', b'[]', b'null', b'{"mcpServers": []}', b'\xff'):
                path.write_bytes(contents)
                for args in (("--check",), ()):
                    result = self.run_installer(home, *args)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(str(path), result.stderr)
                    self.assertIn("Original file preserved" if contents != b'\xff' else "original file preserved", result.stderr)
                    self.assertEqual(path.read_bytes(), contents)
                    self.assertFalse((home / ".local/share/universal-agent-stack").exists())

    def test_blank_configs_allow_preflight_and_real_mocked_install(self):
        with tempfile.TemporaryDirectory() as td:
            home = Path(td)
            root = home / ".local/share/universal-agent-stack"
            paths = {"ROOT": root, "SHARED": home / ".agents/skills", "REFERENCES": root / "reference-packs",
                     "MANIFEST": root / "manifest.json", "BACKUP": root / "backups/fixture",
                     "HOME": home, "CODEX": home / ".codex", "GEMINI": home / ".gemini",
                     "args": stack.P.parse_args(["--profile", "core"])}
            for name, contents in ((".gemini/config/mcp_config.json", b""),
                                   (".gemini/antigravity-cli/mcp_config.json", b"\xef\xbb\xbf{}")):
                path = home / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(contents)
            def stage(tmp, profiles):
                return ({n: (skill(tmp / n, n), "synthetic") for n in stack.PROFILES["core"]["skills"]}, {}, {})
            with patch.multiple(stack, **paths), patch.object(stack, "stage_sources", side_effect=stage), \
                    patch.object(stack, "ensure_tools"), contextlib.redirect_stdout(io.StringIO()):
                stack.install()
            self.assertEqual((home / ".gemini/config/mcp_config.json").read_bytes(), b"")
            self.assertEqual((home / ".gemini/antigravity-cli/mcp_config.json").read_bytes(), b"\xef\xbb\xbf{}")
            self.assertEqual(json.loads((root / "manifest.json").read_text(encoding="utf-8"))["profiles"], ["core"])


class StagingTests(unittest.TestCase):
    def test_only_selected_sources_cloned(self):
        for profile in ("minimal", "core", "bash", "telegram", "homelab"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory() as td:
                cloned = []
                def fake_run(*args, **kwargs):
                    if args[:2] == ("git", "clone"):
                        repo = args[-2].removeprefix("https://github.com/").removesuffix(".git")
                        dest = Path(args[-1])
                        cloned.append(repo)
                        if repo == "addyosmani/agent-skills":
                            for name in stack.ADDY_CORE:
                                skill(dest / "skills" / name, name)
                            skill(dest / "skills" / "unknown-new-workflow", "unknown-new-workflow")
                        elif repo == "affaan-m/ECC":
                            skill(dest / "skills/search-first", "search-first")
                        elif repo == "upstash/context7":
                            skill(dest / "skills/find-docs", "find-docs")
                        elif repo == "wshobson/agents":
                            for name in stack.PROFILES["bash"]["skills"]:
                                skill(dest / "plugins/shell-scripting/skills" / name, name)
                        else:
                            self.fail(f"Unselected repo cloned: {repo}")
                    return "a" * 40 if kwargs.get("capture") else None
                with patch.object(stack, "run", side_effect=fake_run), contextlib.redirect_stdout(io.StringIO()):
                    skills, revisions, refs = stack.stage_sources(Path(td), stack.resolve_profiles([profile], {}))
                expected = set(stack.PROFILES[profile]["skills"])
                self.assertEqual(set(skills), expected)
                self.assertFalse(refs)
                self.assertEqual(set(revisions), set(cloned))
                self.assertEqual(len(cloned), {"bash": 1, "core": 3}.get(profile, 0))


class InstallTests(unittest.TestCase):
    def test_export_idempotency_switch_and_no_global_config_or_tools(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            export = base / "portable"
            home = base / "home"
            home.mkdir()
            config = home / "untouched"
            config.write_text("unchanged", encoding="utf-8")
            def stage(tmp, profiles):
                skills = {n: (skill(tmp / n, n), "synthetic") for n in stack.PROFILES["core"]["skills"]} if "core" in profiles else {}
                if "telegram" in profiles:
                    skills["telegram-development"] = (stack.stage_telegram_skill(tmp), "agent-stack:bundled")
                if "homelab" in profiles:
                    skills["homelab-infrastructure"] = (stack.stage_homelab_skill(tmp), "agent-stack:bundled")
                return skills, {}, {}
            args = stack.P.parse_args(["--export-dir", str(export), "--profile", "telegram"])
            paths = {"ROOT": export, "SHARED": export / "skills", "REFERENCES": export / "reference-packs",
                     "MANIFEST": export / "manifest.json", "BACKUP": export / "backups" / "fixture",
                     "HOME": home, "CODEX": home / ".codex", "GEMINI": home / ".gemini", "args": args}
            with patch.multiple(stack, **paths), patch.object(stack, "stage_sources", side_effect=stage) as staged, \
                 patch.object(stack, "npm_install") as npm, patch.object(stack, "configs", side_effect=AssertionError("global config accessed")), \
                 contextlib.redirect_stdout(io.StringIO()):
                stack.install()
                self.assertEqual(staged.call_count, 1)
                self.assertTrue((export / "skills/telegram-development/SKILL.md").is_file())
                self.assertIn("reference-packs/ next to this exported AGENTS.md", (export / "AGENTS.md").read_text(encoding="utf-8"))
                stack.install()
                self.assertEqual(staged.call_count, 1)
                skill(export / "skills/unmanaged", "unmanaged")
                args.profile = ["homelab"]
                stack.install()
                self.assertFalse((export / "skills/telegram-development").exists())
                self.assertTrue((export / "skills/homelab-infrastructure/SKILL.md").is_file())
                self.assertTrue((export / "skills/unmanaged/SKILL.md").is_file())
                manifest = json.loads((export / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["profiles"], ["homelab"])
                self.assertTrue(any("telegram-development" in str(p) for p in (export / "backups").rglob("SKILL.md")))
                npm.assert_not_called()
            self.assertEqual(config.read_text(encoding="utf-8"), "unchanged")
            self.assertFalse((home / ".codex").exists())
            self.assertFalse((home / ".gemini").exists())

    def test_invalid_manifest_is_rejected_before_path_access(self):
        with tempfile.TemporaryDirectory() as td:
            manifest = Path(td) / "manifest.json"
            for state in ({"skills": {"../outside": {"sha256": "0" * 64}}},
                          {"references": {"../../outside": {"sha256": "0" * 64}}},
                          {"profiles": "core"}, {"skills": []}):
                manifest.write_text(json.dumps(state), encoding="utf-8")
                with patch.object(stack, "MANIFEST", manifest), self.assertRaises(RuntimeError):
                    stack.read_state()

    def test_conflict_detected_without_creating_target(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)
            with self.assertRaises(RuntimeError):
                stack.check_skill_conflicts({}, {"skills": {"../escape": {"sha256": "x"}}}, path / "target")
            self.assertFalse((path / "target").exists())


if __name__ == "__main__":
    unittest.main()
