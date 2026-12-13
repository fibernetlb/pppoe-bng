# Normal / MikroTik Dashboard — v2026.12.13.6

The header selector changes the navigation appearance locally in this browser.
Normal Dashboard keeps the existing sidebar. MikroTik Dashboard uses compact grey
rows, small existing icons, a blue side strip and expandable Interfaces, PPP, IP,
System, Queues, RADIUS and Tools menus. These open existing BNG pages; this is not
RouterOS and adds no RouterOS features. No proprietary images or logos are bundled.

The current page remains open when switching. The choice survives reload through
local storage and falls back to Normal if storage is unavailable. Desktop uses a
pinned sidebar; narrow screens retain the collapsible drawer. Keyboard controls,
focus indicators and the existing authorization/review workflow are retained.
The mode adds no polling, data requests, collectors or configuration APIs.

Install through Updates → Check for updates → Review & install. Compatible with
x86_64 and kernel 6.8.0-149-generic. The signed payload contains only the dashboard
executable. The existing updater restarts the dashboard and configuration agent;
PPPoE servers, addressing, pools, firewall, RADIUS rates and quotas are unchanged.
Software rollback: `sudo bng-update rollback --tag v2026.12.13.6`.

Browser validation covered desktop pinning, IP Pool navigation, PPP Online Users,
mode switching without changing the active page, saved mode after reload, mobile
drawer routing/no horizontal overflow, and Escape returning focus to the selector.
The local preview had its backend disabled: it did not validate real subscriber data.
Automated checks cover syntax, route coverage, storage failures and mode fallbacks,
integration IDs and absence of additional network/polling calls. Backend regressions
and signed-updater compatibility are checked separately before publication.

Apply dashboard-modes.patch to v2026.12.13.5 source. Run the supplied Node test
beside a src directory containing the patched source (Node 24+). Retain the checked-in
web/app.js integration: the existing runtime has historical source/bundle drift.
