# Self-hosting, monitoring and infrastructure as code

## Service lifecycle

Build an existing-service inventory and assign exactly one owner for deploy, config, network, update, backup and health. Distinguish native package, PVE OCI/CT/VM, Docker stack and Podman/systemd. For each app check official docs/version, support matrix, persistent data, secrets, resources, dependencies, ingress and restore. Choose simplest supported placement; avoid adding databases, queues or orchestration layers unless the app needs them.

Use a dashboard (Homarr or existing equivalent) for service links, existing integration health and metadata. It is not necessarily authoritative telemetry or a deployment/update controller. Configure supported integrations through documented capabilities; never invent integration API or embed admin tokens in a browser widget. Keep privileged endpoints scoped. If dashboard cannot check a service, use its existing health endpoint or actual monitoring system rather than claiming healthy.

## Updates and observability

- Collect installed package, image digest/tag, application and OS/hypervisor versions; distinguish version availability from deployed version. Verify release channel, architectural compatibility, changelog, security advisories, migrations and rollback. For an application absent from the bundled release catalog, consult its official release/registry metadata privately, map image tags to immutable digests without pulling or changing the deployment, and respect supported channels. Use existing release notification tooling, package manager and runtime checkers; do not create a second update engine.
- Separate notifying, downloading, staging and applying. Never assume auto-update authorization. Use a staged test/canary or small batch; do not update critical stateful services blindly. Gate update with backup, health and actual client-side checks. Keep release provenance and version inventory private where needed.
- Reuse existing monitoring; choose only required telemetry. Distinguish process alive vs health endpoint vs dependency readiness vs user transaction. Record resource pressures, storage/backup age, failed units, cert expiry, DNS, HTTP responsiveness and alert delivery. Monitor at host, guest and application layers without duplicate agents; test alert and silence rules. Avoid scraping secrets/PII; use minimal retention.
- For incidents, capture timestamped evidence before restarts; isolate failure layer, correlate logs and events, change one variable at a time. Compare baseline and post-change, report unknowns. For resilience test a safe controlled failure, not production shutdown without permission.

## Automation

Use existing Ansible for repeatable host/guest configuration; prefer idempotent fully qualified modules, explicit inventory/group/host scope, vaulted or injected secrets and pinned collections. Review role dependencies, check/diff support (can expose private values and is not a full simulation), test syntax, limit to safe target, re-run for idempotence; never treat check mode as proof of no side effects.

Use Terraform/OpenTofu with a supported provider (verify actual provider schema incl. Proxmox), locked dependencies, state protected from public Git and least-privilege tokens. Distinguish plan vs apply; review plan for replacement/destroy or import before managing existing infrastructure; verify provider-specific cloud-init, network/SDN/storage/SSH requirements. Never apply automatically from unreviewed output or use two controllers for same resources. Use Packer only for genuine image build needs. Leave planning, CI, code style and generic supply-chain workflows to the existing agent-stack skills.

For cloud agents run only in authorized remote context: use delegated API/SSH or approved access path; if network is unavailable, request minimal evidence or produce reviewed config offline. No external proxy/tunnel or credential upload by default. Use existing Agent Browser for authorized GUI work/visual verification, not a new resident MCP.
