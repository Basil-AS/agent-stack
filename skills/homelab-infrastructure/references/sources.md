# Source map

Consult installed help/schema and version-matched vendor docs, then upstream releases/advisories. These are starting points, not proof of current functionality on a target.

- [Proxmox VE administration guide](https://pve.proxmox.com/pve-docs/), [PVE API viewer](https://pve.proxmox.com/pve-docs/api-viewer/), [PVE roadmap](https://pve.proxmox.com/wiki/Roadmap), [Proxmox Backup Server](https://pbs.proxmox.com/docs/).
- [libvirt documentation](https://libvirt.org/docs.html), [QEMU documentation](https://www.qemu.org/docs/master/).
- [Docker Compose reference](https://docs.docker.com/reference/cli/docker/compose/), [Docker security](https://docs.docker.com/engine/security/), [Podman Quadlet](https://docs.podman.io/en/stable/markdown/podman-systemd.unit.5.html).
- [Fedora documentation](https://docs.fedoraproject.org/), [DNF5](https://dnf5.readthedocs.io/), [Debian documentation](https://www.debian.org/doc/), [Ubuntu Server](https://documentation.ubuntu.com/server/), [systemd manuals](https://www.freedesktop.org/software/systemd/man/latest/), [RHEL documentation](https://docs.redhat.com/).
- [OpenWrt docs](https://openwrt.org/docs/start), [nftables wiki](https://wiki.nftables.org/wiki-nftables/), [Traefik](https://doc.traefik.io/traefik/), [Caddy](https://caddyserver.com/docs/), [authentik](https://docs.goauthentik.io/), [Let's Encrypt](https://letsencrypt.org/docs/).
- [OpenZFS](https://openzfs.github.io/openzfs-docs/), [Btrfs](https://btrfs.readthedocs.io/), [Homarr](https://homarr.dev/docs/), [Ansible](https://docs.ansible.com/projects/ansible/latest/), [OpenTofu](https://opentofu.org/docs/), [Terraform](https://developer.hashicorp.com/terraform/docs).

## Design inspiration and provenance

Original domain-specific guidance, informed by the following publicly documented projects; no upstream skill text, code, package or agent orchestration was vendored. Verify their current content and license before reusing any code.

- [kevwillow/proxmox-manager-agent-skill](https://github.com/kevwillow/proxmox-manager-agent-skill): target-side API discovery, task completion, safe scoped access, isolated restore and network rollback.
- [xobotyi/cc-foundry](https://github.com/xobotyi/cc-foundry): Proxmox virtualization and OCI architecture coverage.
- [eddygk/proxmox-ops](https://github.com/eddygk/proxmox-ops) and [Enzojol/claude-homelab-skills](https://github.com/Enzojol/claude-homelab-skills): operations and guardrails.
- [docker/skills](https://github.com/docker/skills): official Docker documentation, Compose/build and destructive-operation guidance.
- [drewid74/ai_skills](https://github.com/drewid74/ai_skills): holistic homelab architecture, storage and recovery.
- [ancoleman/ai-design-components](https://github.com/ancoleman/ai-design-components): systemd-based Linux administration.
- [hashicorp/agent-skills](https://github.com/hashicorp/agent-skills) and [jackson2w/claude-code-skills](https://github.com/jackson2w/claude-code-skills): optional declarative provisioning patterns.
- [linux-system-roles/podman](https://github.com/linux-system-roles/podman): practical Podman configuration role, not an installed skill.

Do not install these entire catalogs. The canonical agent-stack provides common research, security, browser, scripting, test and delivery workflows. Only this skill's domain guidance is globally discovered.
