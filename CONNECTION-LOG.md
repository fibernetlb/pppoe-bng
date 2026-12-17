# PPPoE Connection Log — v2026.12.17.2

Adds Connection Log to the BNG sidebar to observe RADIUS authentication attempts from existing PPPoE servers. Shows time, username, NAS port/interface when supplied, client MAC, NAS/RADIUS IP, observed reply and response time. Search, result filtering, Start/Stop and Clear view are included; accounting observations can optionally be shown.

Collection is manual and stops on Stop, leaving the page or hiding the browser tab. Captures use the activated server endpoint configuration, including changes to the active RADIUS IP, rather than saved drafts or a hard-coded host. At most 500 metadata rows remain in the browser view. Passwords, secrets and packet dumps are not returned or saved.

This is passive observation. Replies are not signature-verified by the view. A missing reply inside a five-second sample is not proof of timeout, and requests/replies outside sample boundaries may be uncorrelated. Local-only authentication that sends no RADIUS request is outside this view.

The temporary capture runs as nobody with only CAP_NET_RAW, a scoped NAS/RADIUS filter, a 20% CPU quota, 32 MiB memory limit and bounded runtime. Existing Torch/capture concurrency controls remain. A truncated-link-payload guard protects the decoder. The exact POST endpoint is included in the authenticated outer routing and CSRF-protected configuration proxy.

The update builds on v2026.12.17.1, retaining its no-restart NAS/RADIUS review and current DSCP/Nexus features. It installs only the dashboard executable and briefly restarts the dashboard and configuration agent. It does not update the RADIUS application, restart PPPoE, activate a RADIUS-IP draft, alter subscriber rates or change quotas.

Install using Updates -> Check -> Review & install, after reviewing the signed update. Rollback is available through the existing updater history.

Validation: targeted native Go tests, metadata privacy and malformed-packet checks, authenticated routing/CSRF tests, UI cancellation/filter checks, existing NAS review behavior tests and a bounded live metadata capture. The first sample was empty because the active RADIUS destination changed independently; the collector follows the activated configuration. The subsequent current-endpoint sample returned authentication and accounting metadata and cancellation completed in about one second.
