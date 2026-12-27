# Docker, OCI, Compose and Podman

First select placement using architecture.md. Identify selected runtime connection (`docker context show`, Podman remote vs local), rootless/rootful, engine/client versions, actual Compose plugin and cgroup/storage/LXC constraints. Avoid accidentally targeting a remote daemon from a controller. Use only intended contexts. Do not mount Docker socket, host root, privileged mode or broad device access as a routine convenience.

## Compose lifecycle

- Follow upstream app's supported deployment; use Compose v2 where present, canonical compose.yaml and explicit project identity. Keep secrets out of Git, image layers, args and logs. Inspect interpolation and relative paths; `docker compose config --quiet` validates without printing resolved secrets. Run only on trusted configuration; a config check is not deployment or health validation.
- Pin/review image versions/digests and architecture; review migrations, healthchecks, ports, network and service dependencies, named volumes and bind paths, UID/GID. Limit capabilities/resources and use non-root/read-only filesystem where compatible. A port bound to all interfaces may be exposed despite an unrelated firewall.
- Before updates, record effective image versions, volume ownership, database-consistent backup, available space and rollback compatibility. Use scoped pull/build only after authorization; recreate the intended service, inspect `docker compose ps`, health and logs; check app from client. Avoid blanket prune, `down -v`, volume removal or implicit upgrade of all stacks. A previous image alone may not undo schema migration.
- Distinguish start order from readiness. Use health-based dependencies only where supported and sensible. Enforce restart and health/recovery policies that cannot cause endless crash/migration loops. Test cold restart and persistent data.
- Prefer Docker official documentation/skills for Dockerfile, Compose spec and build details; use existing engineering skills for build/test/security.

## Podman and Quadlet

- Prefer Podman native rootless where workload and OS permit, with explicit uid mapping, cgroup v2, persistent volumes, network/port and SELinux labels. Check effective config; never turn off SELinux to make mounts work.
- Use Quadlet with version-supported .container/.pod/.volume/.network/.image/.build or other unit types as needed. Keep user and system unit paths distinct; check generator availability, user manager/session and approved linger for boot. Do not treat generated units as ordinary directly enabled units; use the supported [Install] behavior and validate dependencies.
- For conversion from Compose, explicitly map networks, volumes, env/secrets, dependencies/health, restart, capabilities and ports; merge only supported semantics. Check installed generator help; validate a temporary unit directory with documented QUADLET_UNIT_DIRS and generator --dryrun (correct user mode), then verify systemd result; generated unit dry-run is not runtime validation.
- Use `podman ps`, targeted `podman inspect`, `systemctl [--user] status <unit>` and sanitized unit journal. Verify rootless runtime reachability, volume context and user-level reboot behavior. Use `podman auto-update --dry-run` only if installed version supports it and existing auto-update policy applies; never silently enable unattended image updates.
- OCI registry references, image digests, signatures and SBOMs must be verified before trust. Pick one runtime per placement unless migration requires overlap. Do not introduce Podman, Docker and a separate orchestrator just to run a few services.
