# PPPoE BNG updates

Latest signed release: **v2026.12.15.4 — NAS/RADIUS connection reload without PPPoE restarts**.

Use the BNG Updates tab to check and review the signed release. Installation restarts only the dashboard/configuration agent; the saved NAS/RADIUS draft is activated separately through Review without restart.

See [NAS-RADIUS-RELOAD.md](NAS-RADIUS-RELOAD.md) for supported fields, session/accounting behavior and qualification. The generic source delta is [nas-radius-reload.patch](nas-radius-reload.patch). Existing releases remain immutable. Private server configuration, credentials, clone ISO and signing keys are excluded.
