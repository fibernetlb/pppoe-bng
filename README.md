# PPPoE BNG updates

Latest signed release: **v2026.12.15.5 — temporary PAP troubleshooting view**.

Use Updates → Check → Review & install. Installation restarts only the dashboard/configuration agent; it starts no capture and leaves password display disabled. RADIUS Log → Show PAP passwords · 60s → confirm warning → Start live log enables temporary authorized inspection over HTTPS. CHAP passwords remain unavailable.

See [RADIUS-LOG-PAP.md](RADIUS-LOG-PAP.md) and [radius-log-pap.patch](radius-log-pap.patch). The prior [NAS/RADIUS reload without PPPoE restarts](NAS-RADIUS-RELOAD.md) remains included. Private configurations, subscriber credentials, clone ISO and signing keys are excluded from GitHub.
