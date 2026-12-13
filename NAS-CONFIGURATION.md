# v2026.12.13.2 — NAS Configuration

The sidebar now has **NAS Configuration**, directly before RADIUS Attributes.
It contains only **RADIUS NAS IP** and **NAS Identifier**. It fetches settings
when opened or resumed, with no recurring polling. Leaving the page cancels
its pending reads; unsaved edits survive navigation and browser visibility changes.

**Save draft** merges these two fields into the existing shared options using
the server revision. Other RADIUS options and stored secrets are preserved.
Independent per-server settings cannot be silently converted to shared settings:
the editor requires an existing shared RADIUS configuration.

**Review activation** rechecks the revision and opens the existing shared PPPoE
review. It includes all pending PPPoE settings, not only the NAS identity. Read
the changes and restart warning before acknowledging activation. Enabled PPPoE
servers may restart during that later action. Saving a draft does not activate it.

The NAS IP must already be locally assigned and must match the RADIUS NAS entry.
This page does not change interface addressing, external RADIUS registration,
shared secrets, or the NetFlow exporter source. Keep these identities aligned
when planning an actual NAS-address change.

## Installation

On a compatible BNG, use **Updates → Check for updates → Review & install**.
Compatibility: x86_64, kernel `6.8.0-149-generic`, integrated signed updater.
The software payload replaces only `opt/isp-dashboard/isp-dashboard` and restarts
the dashboard and configuration agent. Installation does not restart PPPoE,
activate NAS settings, or change addresses, rates, quotas or credentials.

The release retains the prior VLAN-editor fix. Its separately signed clone-agent
recovery helper remains available and is not automatically executed.
Outbound DNS and HTTPS must work before a BNG can download the update.
Rollback after installation: `sudo bng-update rollback --tag v2026.12.13.2`.

## Source and validation

`nas-configuration.patch` applies to the v2026.12.13.1 dashboard source.
It includes both the TypeScript source and embedded runtime assets.
Run `node test-nas-config.cjs path/to/dashboard/source` after applying it.

Validation passed: 16 UI behavior checks, 15 targeted Go tests covering shared
options/privacy, RADIUS validation, CoA generation, VLAN safeguards and guarded
updates, plus build, signature, archive and installed-updater compatibility checks.
No full end-to-end live NAS identity change was performed. Production dashboard
and PPPoE configuration hashes remained unchanged during the isolated build.
