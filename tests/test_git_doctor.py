import contextlib
import importlib.util
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "git-doctor.py"
SPEC = importlib.util.spec_from_file_location("git_doctor", SCRIPT)
DOCTOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DOCTOR)


class GitDoctorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.repo = self.root / "example repository"
        self.env = {
            k: v for k, v in os.environ.items()
            if not k.startswith(("GIT_", "GH_", "SSH_", "GPG_")) and k != "GNUPGHOME"
        }
        self.env.update(
            HOME=str(self.root),
            USERPROFILE=str(self.root),
            GNUPGHOME=str(self.root / ".gnupg"),
            GIT_CONFIG_GLOBAL=str(self.root / "gitconfig"),
            GIT_CONFIG_NOSYSTEM="1",
        )
        self.command("git", "init", "-q", "--template=", str(self.repo))
        self.git("config", "user.name", "Example Author")
        self.git("config", "user.email", "author@example.com")

    def command(self, *args, check=True):
        return subprocess.run(
            args, env=self.env, check=check, capture_output=True,
            text=True, encoding="utf-8", timeout=30,
        )

    def git(self, *args, check=True):
        return self.command("git", "-C", str(self.repo), *args, check=check)

    def doctor(self, *args, check=True):
        result = self.command(sys.executable, str(SCRIPT), "--repo", str(self.repo), *args, check=False)
        if check:
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        return result

    def test_inventory_leaves_repo_and_home_unchanged(self):
        before = (self.repo / ".git" / "config").read_bytes()
        result = self.doctor()
        self.assertIn("автоподпись коммитов: нет", result.stdout)
        self.assertIn("не подтверждён", result.stdout)
        self.assertFalse((self.root / ".gnupg").exists())
        self.assertEqual((self.repo / ".git" / "config").read_bytes(), before)
        self.assertNotIn("author@example.com", result.stdout)
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH required")
    def test_ssh_probe_signs_and_verifies_without_creating_a_repo_commit(self):
        key = self.root / "test key"
        self.command("ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key))
        public = key.with_suffix(".pub").read_text().split()
        allowed = self.repo / ".git" / "allowed_signers"
        allowed.write_text(f"author@example.com {' '.join(public[:2])}\n", encoding="utf-8")
        self.git("config", "gpg.format", "ssh")
        self.git("config", "user.signingkey", str(key))
        self.git("config", "gpg.ssh.allowedSignersFile", ".git/allowed_signers")
        self.git("config", "commit.gpgsign", "true")

        result = self.doctor("--probe")
        self.assertIn("локальная проверка успешна", result.stdout)
        self.assertNotIn(public[1], result.stdout)
        self.assertNotIn(str(key), result.stdout)
        self.assertNotEqual(self.git("rev-parse", "--verify", "HEAD", check=False).returncode, 0)
        self.assertEqual(self.git("status", "--porcelain").stdout, "")

    def test_probe_reports_missing_signer(self):
        self.git("config", "gpg.format", "ssh")
        self.git("config", "user.signingkey", "missing-signing-key")
        result = self.doctor("--probe", check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn("подпись создать не удалось", result.stdout)
        self.assertNotIn("missing-signing-key", result.stdout)

    def test_github_reports_successful_ssh_exit_one_and_account_mismatch(self):
        key = "ssh-ed25519 example-key"
        replies = [
            subprocess.CompletedProcess([], 0, "example-user\n", ""),
            subprocess.CompletedProcess([], 0, key + "\n", ""),
            subprocess.CompletedProcess([], 1, "", "Hi other-user! You've successfully authenticated"),
        ]
        captured = io.StringIO()
        with patch.object(DOCTOR, "run", side_effect=replies) as run, \
                patch.object(DOCTOR.shutil, "which", return_value="gh"), contextlib.redirect_stdout(captured):
            matches = DOCTOR.inspect_github({key}, key)
        self.assertEqual(matches, {key})
        self.assertIn("вход подтверждён", captured.getvalue())
        self.assertIn("различаются", captured.getvalue())
        self.assertNotIn("other-user", captured.getvalue())
        self.assertNotIn(key, captured.getvalue())
        ssh_args = run.call_args.args
        self.assertIn("StrictHostKeyChecking=yes", ssh_args)
        self.assertIn("UpdateHostKeys=no", ssh_args)


if __name__ == "__main__":
    unittest.main()
