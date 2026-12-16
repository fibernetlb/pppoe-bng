# Unlimited Traffic: DSCP selector

Replaces the ToS value/mask form with one optional numeric DSCP field (0–63). ECN is ignored. DSCP 62 matches IPv4 DS-field bytes 248–251. Blank DSCP adds no new condition; DSCP 0 is a real best-effort match.

Matches remain independent OR conditions and apply to existing IPv4 download bypass. This feature matches packet markings; it does not mark traffic. Existing counters, review/apply, reboot restoration and polling behavior are retained.

Old saved byte matches retain their exact semantics and ownership digest. Their editor shows the previous DSCP/ECN interpretation. Leaving DSCP blank retains them; entering DSCP explicitly replaces them. A separate checkbox removes the previous match. Example: old ToS 62 is DSCP 15 with ECN 2; it is not DSCP 62. No active policy is silently converted during installation.

Qualified by 93 Go checks, 5 JavaScript checks, 13 synthetic packet cases plus disable restoration against actual HTB counters in private network namespaces, and local browser Add/Edit/save/validation/review checks. Production files, active bypass rules and networking were unchanged during qualification.

The signed package replaces only the dashboard executable and briefly restarts the dashboard and configuration agent. It does not restart PPPoE or activate any rules. Install with the existing signed updater; then edit the relevant bypass rule and use Review & Apply. To roll back to an older build after activating DSCP records, first restore the prior bypass policy; older builds do not understand the new DSCP field.
