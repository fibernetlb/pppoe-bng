# Quick Set — v2026.12.14.3

Adds Quick Set at the top of Normal and MikroTik navigation. Four compact cards show saved static addresses, PPPoE profile counts, new-server defaults and shared NAS/RADIUS metadata. Saved settings may include unapplied drafts; counts are not claimed as live readiness.

Shortcuts open existing Interfaces, VLAN, IP, Routes, PPPoE defaults, NAS and RADIUS editors. Quick Set applies no configuration. Activation remains subject to each editor’s existing review controls.

Four authenticated GET requests run in parallel on entry/resume or Reload. No new polling, subprocesses, endpoints or backend services. Requests are cancelled on tab change/browser hide; partial failures retain prior successful values with an explicit error. Secrets are never rendered.

Includes the previously published v2026.12.14.2 runtime visibility repair for Ethernet/VLAN panes. Installation through Updates briefly restarts dashboard/configuration-agent only; it changes no PPPoE configuration, addresses, rates or quotas.

Validation: actual-runtime unit checks for parallel GETs, saved counts/defaults, static filtering, navigation, hidden-tab guard, cancellation and independent errors. Browser fixtures verified Normal/MikroTik entry, populated summary, VLAN/defaults/RADIUS shortcuts. The build uses the prior targeted Go regressions and signed updater verification.

No live installation is performed by this publication. Use Updates → Check → Review & install after approval. Keep private configuration, keys, credentials and clone ISOs outside this repository.
