# Networking, routing, TLS and access

Trace a real request and return path across physical NIC, VLAN/bridge, hypervisor firewall, guest NIC, container bridge/NAT, proxy, application listener and DNS. Track IPv4 and IPv6 separately, including default routes, prefix delegation, MTU, policy routing, asymmetric paths and hairpin/split DNS. Network namespaces have separate interfaces and routes; inspect the right namespace/guest. Avoid dumping sensitive topology to external tools.

## Design and verification

- Divide management, trusted clients, services, IoT and public ingress as required. Keep management/API/SSH private; use the existing VPN or authorized access broker, not public port forwards to solve agent access. Prefer minimal allowed flows, default-deny where appropriate, and discover existing OpenWrt/host/firewall ownership before suggesting new devices or services.
- Map bridge VLAN filtering, trunk/access tags, CIDR, gateway, DHCP/reservations, DNS A/AAAA, port/protocol, interface bindings and firewall. Distinguish L2 from L3 and host vs guest vs runtime; avoid duplicate gateways, overlapping subnets and NAT at every layer.
- When diagnosing use scoped `ip -br addr`, `ip route get <destination>`, `ip -6 route`, `bridge vlan show`, `ss -lntup`, DNS queries from relevant clients, TLS handshake and app HTTP health. Check v4/v6, return path, DNS, firewall and MTU before assuming app failure. Packet captures require authorization, narrow filters and redaction.
- In an existing OpenWrt setup inspect the version, UCI/network/firewall/PBR and actual routing independently; never replace the whole router configuration or expose private device names. Coordinate changes with hypervisor bridges. Examine fallback path and DNS behavior end to end.
- For host firewall/routing/bridge changes stage a validated diff, verified alternative management link/out-of-band console and timed rollback approved by operator; preserve previous config and confirm access from separate session before cancelling rollback. Do not globally disable firewall or flush rules.

## Reverse proxy and identity

Choose existing Traefik, Caddy, Nginx or another maintained proxy; avoid multiple proxies for identical ingress. Track source and effective target port, forwarded headers/trusted proxies, WebSocket/SSE, upload limits, timeout and app base URL. Distinguish local access, split-horizon DNS and external exposure. Validate proxy config and real app path rather than just TLS handshake. Avoid untrusted forwarded headers and direct ingress bypass around auth.

Use supported ACME challenge for the domain and ingress (HTTP/TLS or DNS where appropriate); protect DNS API credentials and certificate state, avoid wildcard credentials when narrower scope works, check certificate SAN, chain, renewal scheduling and expiry. Do not disable upstream certificate verification. Use one identity service (e.g. authentik or existing OIDC provider) when needed. Prefer native OIDC/SAML if app supports it; configure forward auth only for appropriate apps and preserve API/webhook/service access rules. Test login, logout, session expiration, groups and direct bypass; emergency access must be explicitly controlled. Treat dashboards as navigation, not authentication or proof of isolation.
