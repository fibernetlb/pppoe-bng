# PPPoE BNG updates

Latest signed release: **v2026.12.15.6 — table sorting, per-column Find and PAP/CHAP drafts**.

Use Updates → Check → Review & install after approval. Installation restarts only the dashboard/configuration agent and leaves all running PPPoE servers unchanged.

See [TABLE-CONTROLS-AUTH-DRAFTS.md](TABLE-CONTROLS-AUTH-DRAFTS.md) and [table-controls-auth-drafts.patch](table-controls-auth-drafts.patch). New table filters cover loaded rows; native Online Users controls retain their existing scope. PAP/CHAP choices remain drafts: the current Accel-PPP build cannot activate a different method through reload without a server restart.

The previous [temporary PAP log](RADIUS-LOG-PAP.md) and [NAS/RADIUS reload](NAS-RADIUS-RELOAD.md) remain included. Private server configuration, subscriber credentials, clone ISO and signing keys are excluded.
