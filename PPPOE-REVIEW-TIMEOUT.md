# PPPoE shared review timeout — v2026.12.15.3

The backend could successfully review all enabled PPPoE profiles while the browser aborted after 15 seconds. Users saw signal timed out instead of the shared activation confirmation. An earlier stale connection-burst guard was a separate issue; this software change does not clear any transaction guards.

The browser now allows 125 seconds for shared PPPoE review and 45 seconds for individual review, within the existing proxy/server bounds. Shared Apply receives the same 145-second client budget as individual Apply rather than the unrelated 15-second default. Backend activation, rollback and proxy/server deadlines are unchanged.

Shared review displays progress in the visible RADIUS settings toolbar and disables edit/review controls while processing. Duplicate reviews are suppressed. Timeout errors explicitly state that no settings were activated. Responses that finish after navigation cannot open a stale review dialog. Existing acknowledgement and activation guards remain required; review never invokes Apply.

Validation: actual runtime request budgets for shared/individual review/apply and unrelated APIs; progress and duplicate prevention; acknowledgement guard; visible timeout errors; navigation suppression. Browser fixture deliberately delayed shared review by 17 seconds and completed with Activate still disabled, then Cancel. Existing targeted Go regressions and signed updater validation are retained.

Install via Updates → Check → Review & install after approval. Only dashboard/configuration-agent briefly restart under the existing updater. No PPPoE restart or RADIUS IP/rate/quota, WireOS, firewall or network change occurs during software installation. The RADIUS IP migration remains a separate shared activation requiring confirmation.

No private configuration, subscriber records, secrets, signing key or clone ISO is published.
