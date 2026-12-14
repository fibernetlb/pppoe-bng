# Interfaces dashboard — v2026.12.14.1

One Interfaces button in both Normal and MikroTik sidebars opens the complete
Interfaces dashboard. Its top tabs are Interface, Interface List, Ethernet and
VLAN. There is no Interfaces sidebar dropdown. Existing Ethernet/VLAN controls
are reused inside the workspace; previous navigation shortcuts map to those tabs.
The selected inner tab survives refresh. Named list/member editing from the prior
release is included, so installing the prior Interface List release first is optional.

The compact Interface table shows kernel interfaces, including ports without IPs,
VLANs, PPP sessions, bridge/bond/tunnel/virtual and loopback links when available.
It shows R (kernel running) / X (administratively disabled), name, type, actual MTU,
Tx/Rx Mbps, Tx/Rx packets per second, cumulative drops/errors and MAC address.
Linux does not provide MikroTik L2 MTU or FastPath counters, so none are invented.
Tx leaves the BNG interface and Rx enters it; on a client PPP interface, Tx means
subscriber download and Rx means upload. Link types use kernel flags and sysfs
classification and may be generic Virtual/Ethernet for unusual software devices.

Search/type filters and sorting cover the full inventory, while only 25/50/100
rows are rendered per page. Existing cells update in place. Live is optional,
uses the existing dashboard cycle at two-second intervals and stops when another
inner/outer tab is selected or the browser is hidden. Reads are cancellable. Rates
require two recent samples and reset after interface replacement, counter resets
or a long pause. Errors retain the last rows with a visible stale/error message.

The agent performs one metadata inventory and one batched read-only Netlink
counter dump per requested sample. It does not scan process directories, request
addresses, inspect queues or change interfaces. Kernel-counter failures return an
error rather than display fabricated zeros. No background collector is introduced.

Install through Updates → Check for updates → Review & install. Signed x86_64,
kernel 6.8.0-149-generic. Only the dashboard executable is replaced; the dashboard
and configuration agent briefly restart. PPPoE stays running. Installation creates
no interface lists and changes no rates, quotas, firewall, addressing or tuning.
Rollback: sudo bng-update rollback --tag v2026.12.14.1.

Validation covers interface flags/metadata/counters, unavailable inventory, HTTP
methods, named-list regression and CSRF tests. An explicitly enabled native check
reads actual kernel inventory/counters as an unprivileged user without changing
configuration. Browser tests use synthetic in-memory data and check the single
sidebar entry, four contained tabs, rates/direction, full-inventory search,
pagination, filtering, mode switching and restored inner-tab selection. The
standalone Node test covers integration and five visible/live/timing polling guards.

Apply interfaces-workspace.patch to v2026.12.13.7 source. The earlier patch remains
available for upgrades from v2026.12.13.6. Keep the checked-in runtime integration;
the historical source and browser bundle have pre-existing differences.
