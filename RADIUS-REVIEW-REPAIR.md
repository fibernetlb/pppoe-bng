# Restore NAS/RADIUS review without PPPoE restarts

The shared Review activation button was invoking full server regeneration. Unrelated service-name draft validation could prevent the review, and the error was shown in the general server status instead of beside the RADIUS controls.

This update restores the qualified NAS-only review/reload transaction, adds an explicit scope, rejects legacy restart-based shared plans, restores suitable review timeouts, and displays progress and failures beside the button. The button reads Review without restart. Application requires a reviewed token and explicit acknowledgement; the client refuses a plan without mode nas-reload. The shared apply API cannot fall back to restarting servers.

Supported connection fields: NAS identifier/source address, RADIUS address and ports, request timeout and retry count. Other drafts stay pending. Unsupported shared-secret, CoA/module migrations are rejected safely. Reload and guarded rollback never issue PPPoE start/stop/restart commands. The existing RADIUS module is checksum-qualified. Changing destination still requires correct NAS registration, authentication and accounting on the new RADIUS server.

Qualification: 99 Go checks, seven interface behavior checks, local browser modal verification, and a command-restricted read-only review against all 38 active server configurations (0.6 seconds). Tests cover reload-only success/rollback, stale identity rejection, implicit restart rejection, visible errors, wrong response mode, timeouts and late response handling. Production configuration was unchanged.

The signed package replaces only the dashboard executable and briefly restarts the dashboard and configuration agent. It neither activates the saved RADIUS destination nor restarts PPPoE. DSCP bypass controls and the current Nexus integration are retained. After installation, review the saved destination through PPPoE → RADIUS → Review without restart, then inspect and confirm the plan separately.
