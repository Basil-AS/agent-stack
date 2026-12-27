# Topology and placement

## Private inventory model

Build a graph, not a flat list of IPs. Identify each node by confirmed ID, layer, ownership, parent and runtime. For each workload record version/source, required privileges/devices, resource limits, networks/ports, data paths and storage owner, upstream/downstream dependencies, lifecycle manager, backup method and last verified restore. Use aliases in shared reports. A dependency can be a database, resolver, certificate, proxy, mount, device, identity provider, VPN or physical link. Distinguish containment (runs inside) from dependency (needs), traffic (connects to) and replication (copies to).

Start in the actual target shell; `systemd-detect-virt`, `uname -r`, trusted OS-release metadata and platform tools help identify one layer; they do not prove parent topology, nested acceleration or remote versions. Cross-check PVE inventory, guest agent (if installed), VM/CT configuration and runtime context. Container kernel version can be the host's. The presence of a CLI does not prove a running engine or a local daemon.

## Decision matrix

| Placement | Use when | Verify before choosing |
|---|---|---|
| Platform-native OCI application container | Supported image, small self-contained workload, simple ports/volumes and lifecycle | PVE release, stable/preview status and actual OCI feature support, image architecture, entrypoint, UID/GID, env/secret and persistent mounts, health/redeploy semantics, backup coverage |
| Unprivileged system LXC | Linux service needs a distro/systemd and shares host kernel safely | UID/GID mapping, cgroups, security profile, network and mount support |
| KVM/QEMU VM | Independent kernel, Windows, appliance, stricter trust boundary, driver or officially supported Docker/Podman/Compose runtime | Guest OS, CPU flags, storage overhead, guest agent, backup and patching |
| Podman/Quadlet inside suitable Linux host/VM | Rootless or native systemd lifecycle desirable; no Compose-only dependency | Installed Podman + systemd generator, cgroup v2, user session/linger, storage and SELinux |
| Docker Compose inside suitable Linux host/VM | Application upstream ships a coupled Compose stack; engine semantics required | Daemon context, volumes, networking, effective config, supported runtime |
| Nested virtualization | A guest genuinely needs another VM/hypervisor; test/dev or special feature | CPU virtualization flags exposed, KVM support in guest, vendor support, migration limitations, isolation/performance; benchmark real workload |
| Kubernetes | Explicit existing requirement or proven multi-node orchestration need | Operational cost, failure domains, storage, upgrades and recovery; do not choose by default |

An OCI image is a packaging format, not a promise of Docker daemon/Compose compatibility. PVE OCI application containers are LXC-based; do not assume every Docker image, privileged device, multi-container stack, health check, overlay network or update method translates. Prefer a supported VM for Docker/Podman if native deployment fails prerequisites. Avoid privileged LXC plus nesting as a shortcut. Keep hypervisor dedicated to virtualization, storage and management. A bare-metal Fedora server can directly run systemd/Podman when no hypervisor is needed.

## Cross-layer design

- Allocate one lifecycle owner to each layer and service. Avoid two controllers reconciling the same config; dashboards are not orchestrators.
- Draw topology and request/data/management flows. Mark trust and failure domains, edge/gateway, reverse proxy, guest runtime, databases, storage and backup. Avoid exposing all guest service ports by indiscriminately forwarding.
- Minimize redundant moving parts without conflating isolation, fault domains or backups. Group tightly coupled components only when their lifecycle and recovery warrant it, not just because they share an image format.
- Plan explicit IP/port/DNS allocation, IPv6 and MTU, persistent data permissions, secrets outside Git, restart and dependency behavior. Map volume backing at all layers; confirm backup captures actual bytes, not just container config.
- For HA, distinguish guest restart, storage availability, service-level redundancy and disaster recovery. A one-node cluster cannot provide another physical failure domain.
- Roll out one workload at a time; verify cold boot, dependency failure, recovery and client reachability. Prefer upstream supported deployment and measured resource usage over guesses.
