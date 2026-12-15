# NAS / RADIUS reload without PPPoE restarts — v2026.12.15.4

Shared connection Review now prepares an explicit NAS-only reload. It changes NAS identifier, NAS/source IPv4 address, RADIUS host and auth/accounting ports, request timeout and retry count. It preserves every other configuration line; pending pools, DNS, service-name, thread-count, connection-burst, shaping and session-policy edits are excluded. Individual server activation remains a separate disruptive operation with its existing confirmation.

The shared API requires scope=nas; old clients cannot accidentally invoke the previous shared restart. Current file contents, running PID/start identity, draft revision and review caller/expiry are checked again before Apply. Only changed, already-active servers are reloaded sequentially. Neither apply nor rollback issues stop, start or restart. Private backups and a persistent pending-transaction guard protect partial failures. A failed reload restores prior files and reloads the same process; ambiguous ownership requires inspection.

Compatibility is intentionally restricted to the qualified RADIUS module fingerprint. Authentication-module changes, shared-secret changes, CoA enable/disable, CoA port/secret changes, unknown module builds and duplicate/missing options are rejected without restart. Module/socket upgrades need separate qualification rather than an automatic disruptive fallback.

## Accounting and migration limits

Existing sessions remain established and can retain their original NAS identity in interim accounting. New authentication uses the new identity. Keep old NAS addresses and RADIUS NAS registrations available until old sessions end naturally. Removing them early can break accounting. Changing the RADIUS destination does not copy user/quota records, register the NAS or establish UDP connectivity; verify those independently. NetFlow source and external RADIUS configuration are not modified by this update.

## Verification

60 selected Go tests passed, including narrow configuration edits, unsupported changes, same-process checks, stale-review rejection and reload-only rollback. Five frontend checks and JavaScript syntax checks passed. An actual browser fixture displayed the no-restart review with Apply disabled until acknowledgement. A synthetic network/mount namespace test preserved the established PPP session, daemon PID, SID and address across NAS/source/host reload and rollback; new authentication used the new endpoint/identity and existing accounting moved without a duplicate Start. A read-only production review accepted 38 running servers, issuing no mutations. Production files remained unchanged. The existing updater verified the signed manifest, archive and one-file payload.

## Installation

Use Updates → Check → Review & install. The signed package replaces only the dashboard executable and briefly restarts the dashboard/configuration agent. It does not reload or restart PPPoE and does not activate a saved RADIUS draft. After installation, NAS Configuration → Review without restart or PPPoE shared settings → Review NAS / RADIUS reload prepares a separate confirmation. Rates, quotas, addresses and network tuning are unchanged by installation.
