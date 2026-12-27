---
name: homelab-infrastructure
description: Design, inventory, administer, diagnose, migrate and recover self-hosted servers and homelabs, including Proxmox VE/PBS, KVM/QEMU/libvirt, LXC/OCI, Fedora/RHEL/Debian/Ubuntu, Docker Compose, Podman/Quadlet, systemd, nested virtualization, storage, network/DNS/TLS, reverse proxies, identity, updates, backups and dashboards. Use for SSH/API or web-based operations, infrastructure-as-code and cross-layer failures. Not a general coding, security-audit, browser or release workflow.
---

# Homelab infrastructure

## Operating workflow

1. **Establish scope and identity.** Before commands, identify the execution environment and authorized target: local agent, physical host, hypervisor, VM, system LXC, application container, router, or remote API. Do not infer the remote host from a local CLI version. Treat nested KVM separately from containers sharing a kernel. Use existing access with verified SSH host keys or TLS; never expose a management plane to get access. If unable to reach the target, provide a precise read-only collection plan, not fictional results.
2. **Discover before proposing.** Work read-only first; inspect topology, installed versions, config ownership, available resources, services, ports, networks, volumes, backup coverage, update state and dependency edges at the relevant layers. Trace the actual path (client → DNS/routing → proxy → guest → runtime → app → data). Keep a private inventory; use synthetic identifiers in deliverables for public repositories.
3. **Choose the smallest supported design.** Prefer existing platform-native capabilities, then an unprivileged system container, then a VM where a kernel/isolation requirement or supported runtime calls for it. Compare native OCI application containers to Compose/Quadlet based on persistent data, privileges, dependencies, networking, lifecycle and restore requirements. Do not install Docker on the hypervisor, nest runtimes, add Kubernetes, identity providers, dashboards or orchestration layers by default. Assess existing tools first. Consult the Architecture module below.
4. **Verify version and contract.** Read the Freshness module below. Run the bundled read-only `scripts/homelab_check.py probe --component <component>` in an authorized target environment with Python 3.11+ (or collect the documented equivalent commands manually). Use `docs --component <component>` for live checks of public official reference pages; use `releases` only for supported public release feeds. Never send target inventory to external documentation/search tools. Use the actual installed help/schema, version-specific official docs and release/advisory notes before emitting or executing commands. For unsupported/offline evidence mark the contract unverified; stop before consequential changes.
5. **Plan changes.** Identify owner of each configuration, blast radius, expected diff, capacity, user authorization, backup/rollback procedure, order, maintenance window and external health checks. Preview using native validation where available. Require explicit permission for destructive, disruptive, security-boundary, disk, host-network, cluster membership, public exposure, major upgrade and restore-overwrite operations. A request to diagnose is not permission to change. Do not bypass missing credentials, signing, SELinux, AppArmor or TLS verification. No bulk write against unidentified targets.
6. **Apply narrowly.** API or CLI first, SSH where needed; existing browser skill for GUI-only actions, using an authorized session. Prefer declarative idempotent changes and a small reversible batch. Wait for asynchronous tasks to reach terminal success and re-read actual state. Never retry a non-idempotent write just because its response timed out. Use dependency order for start/update and inverse order for stop. Avoid conflicting config managers.
7. **Verify end-to-end.** Check actual state, services, health, logs, network paths from the intended client, app transactions, data persistence, resource pressures, backup and regression. Test restore on an isolated copy with unique identities before claiming recoverability. If evidence differs, stop or execute an authorized rollback; confirm the rollback, do not claim success from a command exit alone.
8. **Report.** Separate verified observations, assumptions, unsupported/previews, actions, results, unresolved risks and exact next steps. Keep secrets/raw private logs/addresses out of public docs, Git and third-party tools. Do not claim real hardware validation from a fixture or from docs availability.

## Reference routing

Read only the relevant modules; load multiple when a task crosses layers.

| Need | Reference |
|---|---|
| Placement, nesting, dependencies, inventory, hypervisor vs guest boundary | [Architecture](references/architecture.md) |
| PVE API, qm/pct, OCI, KVM/libvirt, cluster/HA, migration | [Virtualization](references/virtualization.md) |
| Fedora/RHEL, Debian, Ubuntu, systemd, SELinux/AppArmor, updates | [Linux](references/linux.md) |
| Compose, Podman, Quadlet, rootless, multi-container lifecycle | [Containers](references/containers.md) |
| Bridges, VLAN, IPv6, DNS, reverse proxies, ACME, identity | [Networking](references/networking.md) |
| Storage, PBS, backups, restore, disk and filesystem safety | [Storage and recovery](references/storage-recovery.md) |
| Self-hosted services, dashboards, update management, observability, IaC | [Operations](references/operations.md) |
| Version/source checks and evidence semantics | [Freshness](references/freshness.md) |
| Primary documentation and upstream inspiration | [Sources](references/sources.md) |

Keep the existing general engineering lifecycle, documentation/search, Bash/Python, security, Git/CI, UI and browser skills as owners of their respective concerns. This skill provides infrastructure-specific decisions and checks; do not install another agent orchestration stack. Follow the active repository rules and existing project toolchain.
