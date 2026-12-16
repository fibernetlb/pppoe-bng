# Unlimited Traffic: ToS bypass

Adds optional IPv4 ToS value and mask fields to Add/Edit bypass rules. Decimal 0–255 and hexadecimal 0x00–0xFF are accepted. Empty fields preserve legacy rules; a mask without a value and zero masks are rejected.

An omitted mask means 0xFF (exact byte). Mask 0xFC ignores ECN; DSCP 46 corresponds to ToS 184/0xB8. The stored value is normalized against the mask. Match formula: `(IPv4 ToS & mask) == value`.

ToS is an independent OR condition, consistent with existing bypass rules. Applies only to IPv4 downloads leaving PPP interfaces. No packet remarking, new tracking, extra polling, or authentication changes. Review & Apply is required to activate rules. Existing counters and boot restoration are retained. ToS is a packet marking, not application identity.

Qualification: 90 Go checks; synthetic exact/masked/zero ToS packet tests verify HTB bypass, nonmatching shaping and disable restoration in private network namespaces. Local browser checks cover Add/Edit, canonical values, invalid-mask feedback, legacy blank fields and review confirmation. Production files and networking were not changed.

The signed payload replaces only the dashboard executable. Installation briefly restarts the dashboard and configuration agent, without restarting PPPoE or activating any bypass rules. Retains the current source baseline, including the existing Nexus live-traffic integration.
