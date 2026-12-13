# v2026.12.13.4 — PPPoE on addressed and management interfaces

The PPPoE Servers editor can now review and activate a server on a physical
Ethernet or VLAN interface that already carries an IP address, including the
management/default-route interface. PPPoE discovery/session frames can coexist
with IP services on the same link.

The shared PPPoE review states that existing IP services, management addresses
and routes stay in place, and devices on that Layer-2 segment can discover the
PPPoE server. This is a software capability change; installation does not activate
any PPPoE server or edit its saved settings.

MTU, Ethernet/VLAN eligibility, interface identity, enabled-link, duplicate-server,
host/pool-overlap, RADIUS NAS, readiness and rollback checks remain. Activation
does not flush addresses, replace routes, change MTU or add NAT/firewall rules.
The separate legacy whole-network deployment workflow keeps its protections.

## Install

Use **Updates → Check for updates → Review & install**. Compatibility: x86_64,
kernel `6.8.0-149-generic`, integrated signed updater. The payload replaces only
`opt/isp-dashboard/isp-dashboard` and briefly restarts the dashboard and
configuration agent. Running PPPoE servers keep running. After installation,
review and activate the desired server separately; its normal restart warning
and upstream routing/NAT requirements still apply.

The release retains the previous module-loader repair, NAS Configuration page
and VLAN editor repair. No configuration, credentials or private ISO are
uploaded. Software rollback: `sudo bng-update rollback --tag v2026.12.13.4`.
Rolling back software does not undo later, separately approved server activation.

## Validation

Twenty-two targeted Go tests passed, including successful activation and rollback
on an already-up management interface without address/route/MTU or link-down
commands. Two additional read-only clone tests verified an addressed physical
management interface passes review and an overlapping subscriber pool is rejected.
The isolated network test received a PPPoE PADO response while repeated HTTP
management requests succeeded; interface addresses and routes were unchanged.
Build, signed-manifest/archive and existing-updater compatibility checks passed.
The unchanged frontend retains the prior NAS UI regression coverage. Production
executables and PPPoE configuration files were unchanged during qualification.

No real subscriber session or end-to-end forwarding test was performed by these
fixtures. The native fixture runs a temporary daemon in a separate network
namespace and does not activate a production PPPoE unit.

`pppoe-management-interface.patch` applies to the previous release source. Add
`ppp_management_test.go` to run the Go tests. The clone fixtures require explicitly
setting `ISP_MANAGEMENT_REVIEW_INTERFACE` and only perform read-only network
inventory/review checks. The optional native test requires Linux root, `unshare`,
`ip` and the installed BNG software.
