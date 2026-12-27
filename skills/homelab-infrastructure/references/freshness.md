# Freshness and capability checks

No fixed "latest version" is reliable for a live homelab. Installed CLI, daemon/server, distro packages, features and official docs are distinct evidence. Use the bundled Python 3.11+ standard-library helper from the skill folder. It only runs fixed version/help commands (no install, SSH, sudo, credentials, mutations or intentional daemon query) and optionally fetches fixed public HTTPS documents and release feeds.

    python3 scripts/homelab_check.py probe --component proxmox
    python3 scripts/homelab_check.py probe --component containers
    python3 scripts/homelab_check.py docs --component networking
    python3 scripts/homelab_check.py releases --component containers

Run probe on the authorized target, not on the agent controller unless it is the target. For systems with no Python (e.g. router/appliance) use equivalent installed help and version commands with existing authorized access; do not install Python solely for a check. Output contains recognized numeric CLI versions (not distro/build suffixes), capability marker results, checked UTC timestamp and statuses, not raw CLI output or host identifiers. The clock describes observation time, not upstream release time.

## Interpret results

- `probe`: fixed local binary/version help checks; missing, timeout, nonzero or unexpected format is explicitly unverified. PBS client version is read from the local Debian package database rather than a client command that may consult a configured remote repository. Presence or help token does not show backend support, privilege, live health or suitability. Some tools are mutually exclusive/optional; choose the specific relevant result. No version comparison or intentional network request in this mode; run only trusted installed tools, which are outside the helper's control.
- `docs`: live official pages fetched with TLS verification, bounded body/timeouts, no user-supplied network addresses, no credentials. Check expected topic markers; report SHA-256 for observed content and status (unavailable or changed/unrecognized if missing), not automatic schema validation. Latest/stable docs may not match installed versions. A changed hash is a review signal only; it is not proof of API breakage.
- `releases`: public upstream GitHub latest-release endpoints for selected projects, only accept stable non-draft releases and numeric version tag; date is publication date. Distribution packages, security backports and enterprise channels can differ. This is not an update command or vulnerability assessment.
- An empty selection or any failed requested check returns nonzero. Default `all` is a discovery/report mode and can fail on absent optional tools. Do not present partial results as blanket freshness. Select an exact ID with `--check` or retry with a specific relevant component or use authoritative docs via existing Context7/browser when network blocked.

For material API/command changes, additionally check the actual target API schema/help, required privileges/compatibility, release notes and advisories, and dry-run or validate the exact proposed configuration where supported. Use PVE's API viewer and installed `pvesh usage <path> -v`; check Podman/Compose support with actual help; check provider schemas with installed IaC tooling; check distro vendor guides for upgrade. Do not send private identifiers/errors to public docs tools; query generic method/option names. If live sources or target access are unavailable, label evidence offline/unverified and do not execute consequential changes based on assumptions.
