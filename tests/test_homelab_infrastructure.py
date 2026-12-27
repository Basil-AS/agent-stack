"""Offline regression tests for the standalone homelab skill."""
import ast
import contextlib
import hashlib
import importlib.util
import io
import http.client
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/homelab-infrastructure"
SPEC = importlib.util.spec_from_file_location("homelab_check", SKILL / "scripts/homelab_check.py")
hc = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hc)


class ProbeTests(unittest.TestCase):
    def run_probe(self, key, stdout=b"", stderr=b"", returncode=0):
        with patch.object(hc.os, "get_exec_path", return_value=[str(Path(sys.executable).parent)]), \
             patch.object(hc.shutil, "which", return_value=str(Path(sys.executable).parent / "tool.exe")), \
             patch.object(hc.subprocess, "run", return_value=Mock(
                 returncode=returncode, stdout=stdout, stderr=stderr)) as run:
            result = hc.probe(key, hc.PROBES[key])
        self.assertFalse(run.call_args.kwargs["shell"])
        self.assertEqual(run.call_args.kwargs["stdin"], subprocess.DEVNULL)
        self.assertEqual(run.call_args.args[0][1:], list(hc.PROBES[key][1][1:]))
        self.assertEqual(run.call_args.kwargs["env"]["CHECKPOINT_DISABLE"], "1")
        return result

    def test_pve_version_only(self):
        result = self.run_probe("pve", b"pve-manager/9.3.1/synthetic (running kernel: 7.0.0)\n")
        self.assertEqual(result["version"], "9.3.1")
        self.assertEqual(result["status"], "observed")
        self.assertNotIn("synthetic", json.dumps(result))

    def test_pbs_version_only_uses_package_database(self):
        self.assertEqual(hc.PROBES["pbs-client"][1],
                         ("dpkg-query", "-W", "-f=${Version}", "proxmox-backup-client"))
        result = self.run_probe("pbs-client", b"4.2.16-3")
        self.assertEqual(result["version"], "4.2.16")

    def test_compose_new_major(self):
        self.assertEqual(self.run_probe("compose", b"Docker Compose version v5.1.2")["version"], "5.1.2")

    def test_podman_and_quadlet(self):
        self.assertEqual(self.run_probe("podman", b"podman version 6.1.0")["version"], "6.1.0")
        self.assertEqual(self.run_probe("podman-quadlet", b"Manage Podman Quadlet units")["status"], "observed")

    def test_dnf_four_components(self):
        self.assertEqual(self.run_probe("dnf5", b"dnf5 version 5.2.16.0")["version"], "5.2.16.0")

    def test_malformed_numeric_prefix_never_accepted(self):
        for version in (b"5.1.234567890", b"5.1.2.3.4"):
            self.assertEqual(self.run_probe("docker", b"Docker version " + version)["status"], "unverified")

    def test_implicit_cwd_executable_refused(self):
        with patch.object(hc.os, "get_exec_path", return_value=[str(Path(sys.executable).parent)]), \
             patch.object(hc.shutil, "which", return_value=str(ROOT / "tool.exe")), \
             patch.object(hc.subprocess, "run") as run:
            self.assertEqual(hc.probe("pve", hc.PROBES["pve"])["reason"], "untrusted_executable_location")
        run.assert_not_called()

    def test_help_option_checked_exactly(self):
        self.assertEqual(self.run_probe("compose-config", b"Options: --quiet")["status"], "observed")
        result = self.run_probe("compose-config", b"Options: --format --quietly")
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["missing_markers"], ["--quiet"])

    def test_nonzero_with_valid_output_never_observed(self):
        result = self.run_probe("docker", b"Docker version 29.0.0", returncode=1)
        self.assertEqual(result["reason"], "nonzero_exit")

    def test_malformed_version_redacts_output(self):
        result = self.run_probe("docker", b"unknown token=synthetic-secret")
        self.assertEqual(result["reason"], "unrecognized_version")
        self.assertNotIn("synthetic-secret", json.dumps(result))

    def test_missing_tool_no_execution(self):
        with patch.object(hc.shutil, "which", return_value=None), patch.object(hc.subprocess, "run") as run:
            self.assertEqual(hc.probe("pve", hc.PROBES["pve"])["reason"], "not_installed")
        run.assert_not_called()

    def test_timeout_redacts_command_output(self):
        with patch.object(hc.os, "get_exec_path", return_value=[str(Path(sys.executable).parent)]), \
             patch.object(hc.shutil, "which", return_value=str(Path(sys.executable).parent / "tool.exe")), \
             patch.object(hc.subprocess, "run", side_effect=subprocess.TimeoutExpired("synthetic-key", 1)):
            result = hc.probe("pve", hc.PROBES["pve"])
        self.assertEqual(result["reason"], "timeout")
        self.assertNotIn("synthetic-key", json.dumps(result))

    def test_probe_does_not_fetch(self):
        with patch.object(hc, "fetch") as fetch, patch.object(hc.shutil, "which", return_value=None), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(hc.main(["probe", "--component", "proxmox"]), 2)
        fetch.assert_not_called()
        self.assertFalse(json.loads(out.getvalue())["all_observed"])


class DocumentationTests(unittest.TestCase):
    spec = hc.DOCS["compose-doc"]
    html = b"<h1>docker compose config</h1><code>--quiet</code>"

    def test_official_markers_and_hash(self):
        with patch.object(hc, "fetch", return_value=self.html):
            result = hc.docs("compose-doc", self.spec)
        self.assertEqual(result["status"], "observed")
        self.assertEqual(result["sha256"], hashlib.sha256(self.html).hexdigest())

    def test_missing_markers_fail_closed(self):
        with patch.object(hc, "fetch", return_value=b"<head><title>docker compose config --quiet</title></head><body><h1>Error</h1><script>docker compose config --quiet</script></body>"):
            result = hc.docs("compose-doc", self.spec)
        self.assertEqual(result["reason"], "topic_changed_or_unrecognized")

    def test_unavailable_never_claims_freshness(self):
        with patch.object(hc, "fetch", side_effect=hc.CheckError("source_unavailable")), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(hc.main(["docs", "--component", "docker"]), 2)
        result = json.loads(out.getvalue())
        self.assertFalse(result["all_observed"])
        self.assertEqual(result["scope"], "public_topic_markers_only")

    def test_https_origin_validation(self):
        host = "docs.docker.com"
        self.assertTrue(hc.safe_url("https://docs.docker.com/reference/", host))
        for url in (
            "http://docs.docker.com/reference/",
            "https://docs.docker.com@evil.invalid/reference/",
            "https://evil@docs.docker.com/reference/",
            "https://docs.docker.com:8443/reference/",
            "https://docs.docker.com/reference/?token=x",
            "https://docs.docker.com/reference/#x",
            "https://docs.docker.com.evil.invalid/reference/",
            "https://docs.docker.com/reference/\n",
            "https://api.github.com/repos/example/example",
        ):
            self.assertFalse(hc.safe_url(url, host), url)

    def test_redirect_to_other_host_rejected_before_fetch(self):
        handler = hc.SameHostRedirect("docs.docker.com")
        with self.assertRaises(hc.CheckError):
            handler.redirect_request(None, None, 302, "", {}, "https://evil.invalid/")
        with self.assertRaises(hc.CheckError):
            handler.redirect_request(None, None, 302, "", {}, "http://docs.docker.com/")

    def test_truncated_response_fails_closed(self):
        opener = Mock()
        opener.open.side_effect = http.client.IncompleteRead(b"partial")
        with patch.object(hc.urllib.request, "build_opener", return_value=opener):
            with self.assertRaisesRegex(hc.CheckError, "source_unavailable"):
                hc.fetch(self.spec[1], "text/html")

    def test_fetch_size_bound_and_no_credentials(self):
        response = Mock(status=200)
        response.geturl.return_value = self.spec[1]
        response.headers.get_content_type.return_value = "text/html"
        response.read.return_value = b"x" * (hc.MAX_BODY + 1)
        opener = Mock()
        opener.open.return_value.__enter__ = Mock(return_value=response)
        opener.open.return_value.__exit__ = Mock(return_value=False)
        with patch.object(hc.urllib.request, "build_opener", return_value=opener):
            with self.assertRaisesRegex(hc.CheckError, "invalid_response_size"):
                hc.fetch(self.spec[1], "text/html")
        request = opener.open.call_args.args[0]
        self.assertEqual(request.full_url, self.spec[1])
        self.assertIsNone(request.get_header("Authorization"))
        self.assertIsNone(request.get_header("Cookie"))
        response.read.assert_called_once_with(hc.MAX_BODY + 1)


class ReleaseTests(unittest.TestCase):
    spec = hc.RELEASES["compose"]
    stable = {"draft": False, "prerelease": False, "tag_name": "v5.1.0", "published_at": "2026-12-01T10:00:00Z"}

    def get(self, data):
        with patch.object(hc, "fetch", return_value=json.dumps(data).encode()):
            return hc.release("compose", self.spec)

    def test_stable_release(self):
        result = self.get(self.stable)
        self.assertEqual(result["version"], "5.1.0")
        self.assertEqual(result["status"], "observed")
        self.assertEqual(result["published_at"], self.stable["published_at"])

    def test_no_prerelease_draft_or_unknown(self):
        for changed in ({"prerelease": True}, {"draft": True}, {"tag_name": "v5.0.0-rc.2"},
                        {"tag_name": "synthetic-token"}, {"published_at": "2026-02-31T12:00:00Z"},
                        {"published_at": None}):
            with self.subTest(changed=changed):
                result = self.get({**self.stable, **changed})
                self.assertEqual(result["status"], "unverified")
                self.assertNotIn("synthetic-token", json.dumps(result))

    def test_unexpected_json(self):
        self.assertEqual(self.get([])["status"], "unverified")

    def test_empty_component_not_success(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(hc.main(["releases", "--component", "proxmox"]), 2)
        self.assertEqual(json.loads(out.getvalue())["results"], [])


class PackagingTests(unittest.TestCase):
    def test_all_references_are_reachable(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        paths = re.findall(r"\]\((references/[^)]+)\)", entry)
        self.assertEqual(set(paths), {p.relative_to(SKILL).as_posix() for p in (SKILL / "references").glob("*.md")})
        self.assertEqual(len(paths), len(set(paths)))
        self.assertLess(len(entry.splitlines()), 500)

    def test_only_one_skill_and_minimal_frontmatter(self):
        self.assertEqual(list(SKILL.rglob("SKILL.md")), [SKILL / "SKILL.md"])
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        front = entry.split("---", 2)[1]
        self.assertEqual(re.findall(r"(?m)^(\w+):", front), ["name", "description"])
        self.assertIn("name: homelab-infrastructure", front)

    def test_embedded_bundle_matches_canonical(self):
        run = subprocess.run([sys.executable, str(ROOT / "scripts/embed-homelab-skill.py"), "--check"],
                             cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        installer = (ROOT / "install-agent-stack.sh").read_text(encoding="utf-8")
        line = next(line for line in installer.splitlines() if line.startswith("HOMELAB_SKILL = "))
        bundled = ast.literal_eval(line.removeprefix("HOMELAB_SKILL = "))
        self.assertIn("scripts/homelab_check.py", bundled)
        self.assertIn("agents/openai.yaml", bundled)

    def test_core_skill_routing_has_no_new_runtime_dependency(self):
        self.assertEqual(set(hc.COMPONENTS), {"all", "proxmox", "pbs", "virtualization", "linux",
                                              "containers", "docker", "podman", "networking", "storage",
                                              "automation", "services"})
        self.assertEqual({key for key, _ in hc.selected(hc.RELEASES, "containers")}, {"compose", "podman"})
        for _, spec in hc.DOCS.items():
            url = spec[1]
            self.assertTrue(hc.safe_url(url, hc.urllib.parse.urlsplit(url).hostname))


if __name__ == "__main__":
    unittest.main()
