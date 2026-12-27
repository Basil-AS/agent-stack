# Linux systems and service administration

Identify distro, release, actual kernel/container boundary, package manager, init, enabled repositories and server role. Fedora/RHEL and Debian/Ubuntu differ; verify installed tooling, not just familiarity with another distribution. Distinguish Fedora conventional packages from image-based/Atomic systems; inspect the supported update mechanism before proposing commands.

Read-only first: `systemctl --failed`, `systemctl status <unit>`, `journalctl -u <unit> --since <time>`, `systemctl cat <unit>`, `ss -lntup`, `ip -br addr`, `ip route`, `df -hT`, `free -h`, `lsblk`. Select and redact output locally; unit files, command lines and logs may contain secrets. Correlate timestamps, OOM, I/O, CPU/pressure (PSI where supported), cgroup limits, file descriptor limits and application logs. Do not restart just to make errors disappear.

## Changes and updates

- Detect dnf/dnf5, apt, rpm-ostree/bootc as appropriate; inspect installed versions and vendor upgrade guidance. Check available updates without applying; respect exit-code semantics (some check commands return nonzero when updates exist), auto-update policy, reboot requirements and package repo trust. Never blindly apply stale commands or mix package managers on the host. Major upgrades need tested backups, support matrix and rollback.
- Prefer vendor packages, trusted repositories or documented releases; pin where reproducibility requires. Check signatures and checksums/provenance; do not execute fetched install scripts without review. Keep repo credentials/config private.
- For systemd use project/vendor units and override drop-ins rather than overwrite packaged units. Validate with installed `systemd-analyze verify` and inspect dependency ordering, user, environment, mounts, security restrictions and restart policy. Explicitly distinguish user and system managers. Reload daemon only when intended, verify actual enabled/active states and cold boot behavior.
- SELinux on Fedora/RHEL: inspect `getenforce`, policy/context and AVC evidence; correct labels or narrow policy. Keep enforcing. For AppArmor on Debian/Ubuntu inspect actual profiles and denials. Avoid permissive mode, broad chmod/chown and unrestricted capabilities as fixes.
- For firewalld/nftables identify actual firewall owner (also PVE firewall, runtime-generated rules). Do not flush all rules, modify competing managers or accidentally remove the management path. Validate proposed rules and test from a second session.
- For SSH preserve verified host keys, working authentication and current session. Validate changed daemon config using installed tooling before reload; test a separate authorized connection and recovery path.
- Cockpit is an optional UI for systemd/Linux management, not a hypervisor replacement or mandatory agent tool. Use existing browser guidance, keep management private and avoid duplicate panels.
