#!/usr/bin/env python3
"""Read-only local version/help probes and opt-in public documentation checks."""
import argparse
from datetime import datetime, timezone
import hashlib
import http.client
from html.parser import HTMLParser
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

TIMEOUT = 8
MAX_BODY = 8 * 1024 * 1024
VERSION = r"(\d{1,4}(?:\.\d{1,5}){1,3})(?![\d.])"

# Each invocation is fixed: no shell, supplied paths, target IDs or remote credentials.
PROBES = {
    "pve": ("proxmox", ("pveversion",), r"(?m)^pve-manager/" + VERSION),
    "qemu": ("proxmox", ("qm", "help", "config"), None, ("qm config",)),
    "lxc": ("proxmox", ("pct", "help", "create"), None, ("pct create",)),
    "pve-api": ("proxmox", ("pvesh", "help", "usage"), None, ("pvesh usage",)),
    "pbs-client": ("pbs", ("dpkg-query", "-W", "-f=${Version}", "proxmox-backup-client"), r"(?m)^(?:[0-9]+:)?" + VERSION),
    "libvirt": ("virtualization", ("virsh", "--version"), r"(?m)^" + VERSION),
    "kernel": ("linux", ("uname", "-r"), r"(?m)^" + VERSION),
    "systemd": ("linux", ("systemctl", "--version"), r"(?m)^systemd (\d{1,4}(?:\.\d{1,4})?)\b"),
    "systemd-verify": ("linux", ("systemd-analyze", "--help"), None, ("verify",)),
    "dnf5": ("linux", ("dnf5", "--version"), r"(?im)^dnf5\s+version\s+" + VERSION),
    "docker": ("docker", ("docker", "--version"), r"(?m)^Docker version " + VERSION),
    "compose": ("docker", ("docker", "compose", "version"), r"(?m)^Docker Compose version v?" + VERSION),
    "compose-config": ("docker", ("docker", "compose", "config", "--help"), None, ("--quiet",)),
    "podman": ("podman", ("podman", "--version"), r"(?m)^podman version " + VERSION),
    "podman-quadlet": ("podman", ("podman", "quadlet", "--help"), None, ("quadlet",)),
    "iproute2": ("networking", ("ip", "-Version"), r"iproute2[- ]" + VERSION),
    "nftables": ("networking", ("nft", "--version"), r"(?m)^nftables v?" + VERSION),
    "zfs": ("storage", ("zfs", "--version"), r"(?m)^zfs-" + VERSION),
    "btrfs": ("storage", ("btrfs", "--version"), r"(?m)^btrfs-progs v?" + VERSION),
    "ansible": ("automation", ("ansible", "--version"), r"(?m)^ansible \[core " + VERSION),
    "tofu": ("automation", ("tofu", "version"), r"(?m)^OpenTofu v" + VERSION),
    "terraform": ("automation", ("terraform", "version"), r"(?m)^Terraform v" + VERSION),
}

# Markers probe the documented topic, not complete schema or actual backend support.
DOCS = {
    "pve-ct": ("proxmox", "https://pve.proxmox.com/pve-docs/pct.1.html", ("pct", "create", "unprivileged")),
    "pve-oci": ("proxmox", "https://pve.proxmox.com/pve-docs/chapter-pct.html", ("oci images", "application containers", "lxc")),
    "pve-vm": ("proxmox", "https://pve.proxmox.com/pve-docs/qm.1.html", ("qm", "snapshot", "migrate")),
    "pve-api-doc": ("proxmox", "https://pve.proxmox.com/pve-docs/pvesh.1.html", ("pvesh", "usage")),
    "pbs-maintenance": ("pbs", "https://pbs.proxmox.com/docs/maintenance.html", ("verify", "garbage collection")),
    "libvirt-guide": ("virtualization", "https://libvirt.org/formatdomain.html", ("domain", "devices")),
    "systemd-guide": ("linux", "https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html", ("systemd-analyze", "verify")),
    "dnf5-guide": ("linux", "https://dnf5.readthedocs.io/en/stable/commands/check-upgrade.8.html", ("check-upgrade",)),
    "compose-doc": ("docker", "https://docs.docker.com/reference/cli/docker/compose/config/", ("docker compose config", "--quiet")),
    "podman-doc": ("podman", "https://docs.podman.io/en/stable/markdown/podman-systemd.unit.5.html", ("quadlet", "dryrun", "rootless")),
    "traefik-acme": ("networking", "https://doc.traefik.io/traefik/https/acme/", ("acme", "challenge")),
    "caddy-tls": ("networking", "https://caddyserver.com/docs/automatic-https", ("automatic https", "certificate")),
    "zfs-guide": ("storage", "https://openzfs.github.io/openzfs-docs/man/master/8/zpool-status.8.html", ("zpool status",)),
    "ansible-check": ("automation", "https://docs.ansible.com/projects/ansible/latest/playbook_guide/playbooks_checkmode.html", ("check mode", "diff mode")),
    "tofu-plan": ("automation", "https://opentofu.org/docs/cli/commands/plan/", ("tofu plan",)),
    "homarr-doc": ("services", "https://homarr.dev/docs/", ("homarr",)),
    "authentik-doc": ("services", "https://docs.goauthentik.io/", ("authentik",)),
}
RELEASES = {
    "compose": ("docker", "docker/compose"),
    "podman": ("podman", "containers/podman"),
    "tofu": ("automation", "opentofu/opentofu"),
    "traefik": ("networking", "traefik/traefik"),
    "caddy": ("networking", "caddyserver/caddy"),
    "homarr": ("services", "homarr-labs/homarr"),
}
COMPONENTS = ("all", "proxmox", "pbs", "virtualization", "linux", "containers",
              "docker", "podman", "networking", "storage", "automation", "services")
HOSTS = frozenset(urllib.parse.urlsplit(item[1]).hostname for item in DOCS.values()) | {"api.github.com"}


class CheckError(Exception):
    pass


def selected(catalog, component):
    groups = {"docker", "podman"} if component == "containers" else {component}
    return [(key, item) for key, item in catalog.items()
            if component == "all" or item[0] in groups]


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def probe(name, spec):
    _, command, pattern, *options = spec
    result = {"check": name, "command": list(command), "status": "unverified"}
    # Reject implicit cwd/relative PATH lookup: a project checkout may contain
    # a malicious executable with a familiar CLI name.
    path_entries = [part for part in os.get_exec_path() if os.path.isabs(part)]
    exe = shutil.which(command[0], path=os.pathsep.join(path_entries)) if path_entries else None
    if not exe:
        return {**result, "reason": "not_installed"}
    # Windows may insert the current directory even with a supplied PATH.
    if not os.path.isabs(exe) or os.path.normcase(os.path.abspath(os.path.dirname(exe))) not in {
            os.path.normcase(os.path.abspath(part)) for part in path_entries}:
        return {**result, "reason": "untrusted_executable_location"}
    try:
        # Windows batch scripts may invoke a shell even with shell=False; reject
        # them. These checks are intended for installed native executables/scripts.
        if sys.platform == "win32" and not exe.lower().endswith(".exe"):
            return {**result, "reason": "unsupported_executable"}
        run = subprocess.run([exe, *command[1:]], shell=False, stdin=subprocess.DEVNULL,
                             capture_output=True, timeout=TIMEOUT, check=False,
                             env={**os.environ, "CHECKPOINT_DISABLE": "1"})
    except subprocess.TimeoutExpired:
        return {**result, "reason": "timeout"}
    except OSError:
        return {**result, "reason": "execution_failed"}
    if run.returncode != 0:
        return {**result, "reason": "nonzero_exit"}
    output = (run.stdout + b"\n" + run.stderr).decode("utf-8", errors="replace")
    if pattern:
        match = re.search(pattern, output)
        if not match:
            return {**result, "reason": "unrecognized_version"}
        return {**result, "status": "observed", "version": match.group(1), "version_scope": "numeric_cli_version"}
    markers = options[0]
    missing = [marker for marker in markers if not has_marker(output, marker)]
    if missing:
        return {**result, "reason": "help_changed_or_unsupported", "missing_markers": missing}
    return {**result, "status": "observed", "help_markers": list(markers)}


def has_marker(text, marker):
    # Avoid accepting a different option with the same prefix (e.g. --quietly).
    needle = re.escape(marker.casefold())
    if marker.startswith("--"):
        needle = r"(?<![\w-])" + needle + r"(?![\w-])"
    return re.search(needle, text.casefold()) is not None


def safe_url(url, host):
    try:
        parsed = urllib.parse.urlsplit(url)
        return (parsed.scheme == "https" and parsed.hostname == host and host in HOSTS
                and parsed.username is None and parsed.password is None
                and parsed.port in (None, 443) and not parsed.query and not parsed.fragment
                and not any(ord(ch) < 33 for ch in url))
    except ValueError:
        return False


class SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, host):
        self.host = host

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not safe_url(newurl, self.host):
            raise CheckError("redirect_outside_public_source")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, accept):
    host = urllib.parse.urlsplit(url).hostname
    if not safe_url(url, host):
        raise CheckError("invalid_public_source")
    # No ambient proxies, credentials, cookies, custom headers or private data.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), SameHostRedirect(host))
    request = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "homelab-infrastructure/1"})
    try:
        with opener.open(request, timeout=TIMEOUT) as response:
            if response.status != 200 or not safe_url(response.geturl(), host):
                raise CheckError("unexpected_response")
            media_type = response.headers.get_content_type()
            allowed_types = {"application/json"} if accept == "application/json" else {"text/html", "text/plain", "text/markdown"}
            if media_type not in allowed_types:
                raise CheckError("unexpected_content_type")
            data = response.read(MAX_BODY + 1)
    except (OSError, urllib.error.URLError, http.client.HTTPException, ValueError):
        raise CheckError("source_unavailable") from None
    if not data or len(data) > MAX_BODY:
        raise CheckError("invalid_response_size")
    return data


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "head", "template"}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "head", "template"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def docs(name, spec):
    _, url, markers = spec
    result = {"check": name, "source": url, "status": "unverified"}
    try:
        data = fetch(url, "text/html, text/plain;q=0.9")
        parser = VisibleText()
        parser.feed(data.decode("utf-8", errors="replace"))
        parser.close()
    except (CheckError, ValueError) as exc:
        return {**result, "reason": str(exc) if isinstance(exc, CheckError) else "unrecognized_document"}
    visible = " ".join(" ".join(parser.parts).split()).casefold()
    missing = [m for m in markers if not has_marker(visible, m)]
    result["sha256"] = hashlib.sha256(data).hexdigest()
    if missing:
        return {**result, "reason": "topic_changed_or_unrecognized", "missing_markers": missing}
    return {**result, "status": "observed", "topic_markers": list(markers)}


def release(name, spec):
    _, repo = spec
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    result = {"check": name, "source": url, "status": "unverified"}
    try:
        data = json.loads(fetch(url, "application/json"))
        if not isinstance(data, dict) or data.get("draft") is not False or data.get("prerelease") is not False:
            raise CheckError("not_stable_release")
        tag, date = data.get("tag_name"), data.get("published_at")
        if not isinstance(tag, str) or not re.fullmatch("v?" + VERSION, tag):
            raise CheckError("unrecognized_release_tag")
        if not isinstance(date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", date):
            raise CheckError("unrecognized_release_date")
        datetime.fromisoformat(date)
        return {**result, "status": "observed", "version": tag.removeprefix("v"), "published_at": date}
    except (CheckError, ValueError, UnicodeError) as exc:
        return {**result, "reason": str(exc) if isinstance(exc, CheckError) else "unrecognized_release_response"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("probe", "docs", "releases"))
    parser.add_argument("--component", choices=COMPONENTS, default="all")
    parser.add_argument("--check", help="select one exact fixed check ID within the component")
    args = parser.parse_args(argv)
    catalog, operation = {"probe": (PROBES, probe), "docs": (DOCS, docs),
                          "releases": (RELEASES, release)}[args.mode]
    entries = selected(catalog, args.component)
    if args.check is not None:
        entries = [(key, item) for key, item in entries if key == args.check]
        if not entries:
            parser.error("check ID is not included in the selected mode/component")
    results = [operation(key, item) for key, item in entries]
    observed = bool(results) and all(item["status"] == "observed" for item in results)
    print(json.dumps({"mode": args.mode, "component": args.component,
                      "checked_at": utc_now(), "all_observed": observed,
                      "scope": {"probe": "local_cli_only", "docs": "public_topic_markers_only",
                                "releases": "upstream_stable_release_only"}[args.mode],
                      "results": results}, indent=2))
    return 0 if observed else 2


if __name__ == "__main__":
    sys.exit(main())
