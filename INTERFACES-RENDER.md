# Interfaces pane rendering — v2026.12.14.2

Fixes three browser visibility guards left over from standalone Ethernet/VLAN
pages. The network-only summary request succeeded in the unified workspace, but
Ethernet rendering still required selectedDashboardTab=ethernet; the workspace
uses network_interfaces. Ethernet therefore stayed at Loading interfaces. VLAN
metric/parent refresh had the same route mismatch.

The renderer now checks the actual child-panel visibility, and networkViewVisible
recognizes only the Ethernet/VLAN workspace views. Hidden-table/resource collection
stays paused. No timer, polling interval, backend or network setting changes.

Validation executes the real bundled summary function with network-only fixture
responses for both inner panes and verifies that hidden panes do not render. The
browser fixture now provides a valid network-only summary and VLAN inventory, so
it checks loaded Ethernet rows and VLAN metrics instead of visibility alone.

Install with the existing signed Updates workflow. It briefly restarts only the
dashboard and configuration agent. PPPoE stays running; no interface lists,
addresses, rates, quotas or firewall rules change. Includes all previous features.
Rollback: sudo bng-update rollback --tag v2026.12.14.2.

The patch targets the checked-in browser runtime because historical TypeScript
sources have pre-existing drift. Do not regenerate the entire bundle as part of
this small fix. Apply interfaces-render.patch to v2026.12.14.1 source.
