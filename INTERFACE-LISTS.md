# Interface List — v2026.12.13.7

Adds named interface lists with members, inspired by MikroTik's Interface List
window. The normal sidebar has Interface List; MikroTik mode places it under
Interfaces. Lists and Members are separate compact tables with search, sorting,
popup Add/Edit, Enable/Disable and Delete-from-draft controls.

Create a list such as WAN or LAN, then assign persistent network interfaces.
The all-pppoe member denotes dynamic client PPP interfaces, avoiding stale pppN
session names. Interfaces can belong to multiple lists; duplicates within a
list are rejected. Disabled entries remain saved. Deleting a list deletes its
draft memberships only, never the underlying interfaces.

Edits save a draft. Review & Apply shows the published and proposed lists before
publishing. These are stored group definitions: they are not yet connected to
firewall, routing, shaping or PPPoE interface selectors. Publishing membership
does not alter network policy, link state, addresses or sessions. No existing
MikroTik configuration or lists are imported automatically.

The state is atomically saved as a root-only interface-lists.json file. Reviews
expire after five minutes, are bound to caller and draft revision, and recheck
selected enabled interfaces' kernel index/MAC before Apply. A vanished/replaced
interface blocks publication. Disabled missing members can remain for later edits.
The dynamic all-pppoe selector is not invalidated by normal session reconnects.
Published and draft snapshots survive reboot. Missing/corrupt inventories or state
fail safely. The feature runs no timers: reads occur on page entry/resume or Reload,
and pending reads are cancelled on tab change/browser hide.

Install through Updates → Check for updates → Review & install. Signed x86_64
payload for kernel 6.8.0-149-generic replaces only the dashboard executable; the
existing updater restarts the dashboard and configuration agent. Installation
creates no lists and does not restart PPPoE or change existing network policies.
Rollback: sudo bng-update rollback --tag v2026.12.13.7. Published group data stays
on disk after software rollback; the preceding version does not use it.

Validation covers lifecycle/private persistence, published-versus-draft isolation,
stale caller/revision/expiry, replay, missing/replaced interfaces, corrupt state,
duplicate names/members, invalid interfaces, methods and CSRF protections. Browser
checks use synthetic in-memory fixture data: create/edit/delete, toggles, duplicate
warning, review/publish, search/sort, both sidebar modes and mobile editor fit.
No production configuration is used in those browser tests. Signed updater,
backend regressions and build checks are completed before publication.

Apply interface-lists.patch to v2026.12.13.6 source. Run the UI integration test
beside a src directory with Node 24+; Go tests use temporary fixture state and
mock inventories. Do not run unrelated network-mutating tests as root on a BNG.
