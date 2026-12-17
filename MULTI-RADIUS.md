# Multiple RADIUS replicas — v2026.12.17.3

PPPoE -> RADIUS now distinguishes Primary RADIUS IP and a table of up to seven backup RADIUS addresses. Add/Edit opens a dialog; Enable/Disable/Delete changes a draft. New rows start disabled. The replicas share NAS identity, NAS/CoA credentials and authentication/accounting ports. Existing single-server configurations and defaults are preserved.

Save settings stores only a draft. Review without restart remains a separate guarded activation. An enabled-backup activation requires the operator to confirm that replicas have synchronized credentials, policies and quota state and a single active automatic CoA controller. This is a manual readiness declaration, not an automated health or database-replication check. Changing endpoints clears it in the editor.

Authentication uses native Accel-PPP primary/backup behavior: unreachable primaries can fail over; a healthy primary's rejection remains final. This is redundancy for equivalent replicas, not username discovery across independent user databases. Multiple backups use Accel-PPP's backup selection; their display order is not a strict per-username routing policy.

Generated server entries, existing-session accounting, loaded-host verification, Connection Log endpoints and the authenticated shared CoA relay support the activated replica set. Native server entries use fail-timeout=10 and max-fail=2 when backups are enabled. NAS reload preserves other configuration bytes and rejects foreign secrets/options. Rollback reloads configurations without restarting PPPoE.

A reviewed multi-server activation briefly refreshes only the shared CoA relay so it loads the installed multi-source implementation. This is explicitly shown in the activation review. PPPoE daemons, subscriber interfaces and queues are not restarted. CoA retains source, shared-secret, packet/signature and target checks. Replicas must use the configured shared CoA secret. Activating multiple active policy writers with inconsistent data is unsupported.

This release does not copy user/password databases, replicate quota ledgers, change NetFlow destinations, migrate either RADIUS application, or implement complete accounting/NetFlow high availability. Those are separate prerequisites for full RADIUS service redundancy. Merely adding the IPs is not a complete HA deployment.

Installation replaces only the signed dashboard executable and briefly restarts the dashboard and configuration agent. It creates/enables no backup, changes no saved RADIUS destination, and makes no rate, quota, NetFlow or RADIUS application changes. The CoA relay refresh occurs only during later reviewed multi-server activation, not software installation.

Validation: 117 targeted Go checks, backup-editor tests, existing NAS-review and connection-log UI checks, and local browser checks of Add/Edit/Enable/Disable/Delete and draft save/reload. An isolated native PPPoE test verified backup authentication/accounting on primary outage, final rejection from a healthy primary, existing-session and daemon-PID preservation, and reload-only rollback. Production configuration and PPPoE processes were not changed by qualification. Signed-archive and existing-updater review checks passed.

Use Updates -> Check -> Review & install after approval. Then configure backups in PPPoE -> RADIUS. Do not declare replicas ready until their credentials and policy/quota synchronization are verified. Existing updater history provides software rollback; remove/disable activated backups through a fresh NAS review before rolling back to a version that understands only one endpoint.
