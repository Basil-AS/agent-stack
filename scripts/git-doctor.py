#!/usr/bin/env python3
"""Read-only Git and GitHub diagnostics, with an optional isolated signing probe."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


def run(*args, cwd=None, env=None, data=None, timeout=10):
    try:
        return subprocess.run(
            args, cwd=cwd, env=env, input=data, capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def output(result):
    return result.stdout.strip() if result is not None and result.returncode == 0 else ""


def public_key(value):
    fields = value.strip().removeprefix("key::").split()
    if len(fields) >= 2 and fields[0].startswith(("ssh-", "ecdsa-", "sk-")):
        return " ".join(fields[:2])
    return ""


def read_public(path):
    try:
        return public_key(path.read_text(encoding="utf-8")) if path.is_file() else ""
    except (OSError, UnicodeError):
        return ""


def inventory_ssh_keys(ssh_dir, agent):
    pairs = {
        key for path in ssh_dir.glob("*.pub")
        if path.with_suffix("").is_file() and (key := read_public(path))
    }
    return pairs, pairs | agent


def inspect_github(candidates, configured_key):
    env = {**os.environ, "GH_PROMPT_DISABLED": "1", "GH_NO_UPDATE_NOTIFIER": "1"}
    login = output(run("gh", "api", "--hostname", "github.com", "user", "--jq", ".login", env=env))
    if not shutil.which("gh"):
        print("GitHub CLI: не установлен.")
    elif login:
        print("GitHub CLI: API подтвердил активный аккаунт.")
    else:
        print("GitHub CLI: аккаунт не подтверждён. Проверьте gh auth status --hostname github.com.")

    registered = set()
    if login and (candidates or configured_key):
        response = output(run(
            "gh", "api", "--hostname", "github.com",
            f"users/{login}/ssh_signing_keys?per_page=100", "--paginate",
            "--jq", ".[].key", env=env,
        ))
        registered = {public_key(line) for line in response.splitlines()} - {""}
        print(f"GitHub: доступных кандидатов, совпавших с ключами подписи аккаунта: {len(registered & candidates)}.")
        if configured_key:
            status = "найден как ключ подписи" if configured_key in registered else "совпадение не подтверждено"
            print(f"GitHub: настроенный SSH-ключ — {status}.")

    result = run(
        "ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
        "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no", "git@github.com",
    )
    response = result.stdout + result.stderr if result is not None else ""
    greeting = re.search(r"Hi ([^!\r\n]+)! You've successfully authenticated", response)
    if greeting:
        print("SSH GitHub: вход подтверждён. Код 1 для GitHub без shell ожидаем.")
        if login:
            print("Аккаунты SSH и gh: " + ("совпадают." if greeting[1].casefold() == login.casefold() else "различаются."))
    elif "host key verification failed" in response.lower() or "no host key is known" in response.lower():
        print("SSH GitHub: ключ хоста не принят. Сверьте его с официальными отпечатками GitHub.")
    elif "permission denied" in response.lower():
        print("SSH GitHub: аутентификация отклонена. Проверьте регистрацию ключа доступа и ssh-agent.")
    else:
        print("SSH GitHub: вход не подтверждён. Проверьте OpenSSH, сеть и настройки хоста.")
    return registered & candidates


def signing_probe(git, config, signing_format, repo):
    """Sign an empty Git object without touching refs, index or user configuration."""
    # The probe must never inherit an object directory or index from a calling hook.
    local_vars = output(git("rev-parse", "--local-env-vars")).splitlines()
    env = {k: v for k, v in os.environ.items() if k not in local_vars}
    options = [
        "user.name", "user.email", "user.signingkey", "gpg.format", "gpg.program",
        "gpg.openpgp.program", "gpg.x509.program", "gpg.ssh.program",
        "gpg.ssh.defaultKeyCommand", "gpg.ssh.allowedSignersFile", "gpg.ssh.revocationFile",
    ]
    values = {key: config(key) for key in options}
    for key in ("gpg.ssh.allowedSignersFile", "gpg.ssh.revocationFile"):
        if values[key]:
            values[key] = str(repo / Path(values[key]).expanduser())
    signing_key = values["user.signingkey"]
    if signing_format == "ssh" and signing_key and not public_key(signing_key):
        values["user.signingkey"] = str(repo / Path(signing_key).expanduser())

    flags = [arg for key, value in values.items() if value for arg in ("-c", f"{key}={value}")]
    with tempfile.TemporaryDirectory(prefix="agent-stack-sign-") as directory:
        def isolated(*args, **kwargs):
            return run("git", "-C", directory, *flags, *args, env=env, **kwargs)

        initialized = isolated("init", "--bare", "--template=")
        if initialized is None or initialized.returncode:
            return False, False
        tree = output(isolated("mktree", data=""))
        commit = output(isolated("commit-tree", "-S", tree, "-m", "Agent Stack signing probe", timeout=25)) if tree else ""
        if not commit:
            return False, False
        verification = isolated("verify-commit", commit)
        return True, verification is not None and verification.returncode == 0


def main():
    parser = argparse.ArgumentParser(description="Проверка Git, SSH-подписи и GitHub без изменения настроек.")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="каталог проекта (по умолчанию текущий)")
    parser.add_argument("--github", action="store_true", help="проверить HTTPS API GitHub и ssh -T")
    parser.add_argument("--probe", action="store_true", help="проверить подпись во временном репозитории; только для доверенного проекта")
    args = parser.parse_args()
    if not args.repo.is_dir() or not shutil.which("git"):
        parser.error("нужны Git в PATH и существующий каталог")
    repo = args.repo.resolve()

    def git(*args):
        return run("git", *args, cwd=repo)

    def config(key):
        return output(git("config", "--get", key))

    signing_format = config("gpg.format") or "openpgp"
    signing_on = output(git("config", "--bool", "--get", "commit.gpgsign"))
    key_setting = config("user.signingkey")
    configured_key = ""
    if signing_format == "ssh" and key_setting:
        key_path = repo / Path(key_setting).expanduser()
        configured_key = public_key(key_setting) or read_public(
            key_path if key_path.suffix == ".pub" else Path(str(key_path) + ".pub"),
        )
    visible_format = signing_format if signing_format in {"ssh", "openpgp", "x509"} else "неподдерживаемый"
    print(f"Git: формат {visible_format}; автоподпись коммитов: {'да' if signing_on == 'true' else 'нет'}.")
    print(f"Git: идентичность коммитера {'доступна' if output(git('var', 'GIT_COMMITTER_IDENT')) else 'не подтверждена'}.")
    origin = output(git("remote", "get-url", "--push", "origin"))
    transport = "HTTPS" if origin.startswith("https://") else "SSH" if origin.startswith(("ssh://", "git@")) else "иной или отсутствует"
    print(f"Git: транспорт push для origin — {transport}.")
    print(f"OpenSSH: ssh {'доступен' if shutil.which('ssh') else 'отсутствует'}; "
          f"ssh-keygen {'доступен' if shutil.which('ssh-keygen') else 'отсутствует'}.")

    agent = {public_key(line) for line in output(run("ssh-add", "-L")).splitlines()} - {""}
    pairs, candidates = inventory_ssh_keys(Path.home() / ".ssh", agent)
    print(f"SSH: пар файлов с публичным ключом: {len(pairs)}; ключей в агенте: {len(agent)}.")
    gnupg_dir = Path(os.environ.get("GNUPGHOME") or Path.home() / ".gnupg")
    gpg_records = run(
        "gpg", "--batch", "--no-autostart", "--lock-never", "--trust-model", "always",
        "--with-colons", "--list-secret-keys",
    ) if (gnupg_dir / "pubring.kbx").is_file() or (gnupg_dir / "pubring.gpg").is_file() else None
    gpg_keys = sum(line.startswith("sec:") for line in output(gpg_records).splitlines())
    print(f"OpenPGP: обнаружено записей о секретных ключах: {gpg_keys}; агент не запускается.")
    signer_file = config("gpg.ssh.allowedSignersFile")
    if signing_format == "ssh":
        trust_ready = bool(signer_file and (repo / Path(signer_file).expanduser()).is_file())
        print(f"SSH: файл доверенных подписантов {'доступен' if trust_ready else 'не подтверждён'}.")

    matches = inspect_github(candidates, configured_key) if args.github else set()
    if args.probe:
        signed, verified = signing_probe(git, config, signing_format, repo)
        if not signed:
            print("Проба: подпись создать не удалось. Проверьте ключ, исполнитель подписи и доступ из этой оболочки.")
            return 1
        print("Проба: подпись создана; " + ("локальная проверка успешна." if verified else "локальное доверие не подтверждено."))
    if key_setting or signing_on == "true" or signing_format in {"ssh", "x509"} or gpg_keys:
        print("Выбор: сначала проверьте действующую схему или политику команды; сохраняйте рабочую подпись.")
    elif len(matches) == 1:
        print("Выбор: начните с единственного доступного SSH-кандидата, уже зарегистрированного для подписи; подтвердите пробой.")
    elif candidates and shutil.which("ssh-keygen"):
        print("Выбор: SSH подходит при отсутствии иной политики. Выберите свой ключ явно и подтвердите пробой.")
    else:
        print("Выбор: в этой среде подписант не подтверждён. Используйте поддерживаемый командой ключ или сервис подписи.")
    return 0


if __name__ == "__main__":
    # Windows pipes can default to an encoding that cannot represent Russian.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
