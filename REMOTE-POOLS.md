# v2026.12.13.5 — remote pool updates and disabled clone profiles

Remote-pool Review & apply could be blocked by an obsolete local gateway range
in a stopped clone profile, even when every running PPPoE server already used
the current local range. The error incorrectly required activating old profiles
before publishing remote pool changes.

The candidate builder now excludes a profile from applied-runtime compatibility
checks only when the dashboard marks it disabled and a fresh systemd query
positively reports: loaded, inactive, disabled at boot, and MainPID zero. Active,
activating, boot-enabled, unknown, failed or ambiguous units keep all compatibility
checks. Draft pool/consumer validation remains in place. If a real local-range
change blocks publication, the error now identifies the server, interface,
configured range and saved range.

The same checks run again during Apply. A profile enabled between Review and
Apply blocks publication if its local range is obsolete. The existing separate
Enable guard still prevents restarting a retired local range; that server must
use its normal Review activation first.

## Installation and use

Use **Updates → Check for updates → Review & install**. Compatibility: x86_64,
kernel `6.8.0-149-generic`, integrated signed updater. Installation replaces only
the dashboard executable and restarts the dashboard and configuration agent.
PPPoE stays running. It applies no pool edits, rewrites no server configuration,
and activates no disabled server.

After installation, use **IP → IP pools → Review & apply pools** to publish the
saved remote ranges. New connections use the selected RADIUS pool; existing
sessions keep their addresses. Routing/NAT must already cover the new ranges.
Actual local gateway changes on active servers still need separate activation.

This release retains management-interface PPPoE support, the module-loader fix,
NAS Configuration and the VLAN editor repair. Software rollback:
`sudo bng-update rollback --tag v2026.12.13.5`. No credentials, private ISO or
server configuration are uploaded. The signed clone-agent helper is separate
and is not automatically executed.

## Validation

Thirty targeted Go tests passed. Added cases cover eligibility, malformed or
unavailable runtime status, live/activating/boot-enabled services, a state change
between review and apply, and preservation of idle server files during publication.
Existing pool token/revision/backup and retired-local-range Enable tests passed.

An explicitly enabled, read-only clone fixture built a valid remote registry
candidate for 39 servers, identifying 37 stopped/boot-disabled profiles. It
fingerprinted the production executable, pool state, live registry and PPPoE
configuration files before/after; none changed. The fixture did not apply pools
or alter any service. Build, signature/archive and installed-updater compatibility
checks passed. No subscriber address allocation test was needed because the
allocator and published registry format are unchanged.

Apply `remote-pools-idle-profiles.patch` to the previous release source and add
the Go test files. The optional clone test is read-only and requires explicit
`ISP_POOL_IDLE_CLONE_STATE=/var/lib/isp-dashboard-config`; never run unrelated
network-mutating Go tests as root on a production host.
