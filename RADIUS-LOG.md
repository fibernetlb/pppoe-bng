# RADIUS Log — v2026.12.15.1

Adds a RADIUS Log sidebar entry in Normal and MikroTik dashboard modes. Explicit Start/Stop controls passive five-second observations of the NAS/RADIUS IPv4 endpoints read from activated PPPoE configuration files, including configured custom authentication/accounting ports. Usernames, NAS port/interface identifiers, client MAC metadata, NAS/RADIUS addresses, observed Accept/Reject/Challenge/accounting replies and correlated response times are shown. Username/result filters, optional accounting and Clear view operate locally.

No idle polling. Navigation, browser hide, Stop or cancelled HTTP requests stop collection; hidden tabs require Start again. Only one Torch/RADIUS capture may run. Five-second captures use a transient nobody-owned unit, CAP_NET_RAW only, NoNewPrivileges, strict filesystem/home protections, 32 MiB memory and 20% CPU quota. An explicit interrupting timeout stops tcpdump; the unit has an independent seven-second runtime bound. At most 20,000 filtered packets are read per sample; at most 500 metadata rows are returned and retained in browser memory.

PCAP bytes remain in memory and are never written to files or sent to the browser. Only User-Name, Calling-Station-Id and NAS-Port-Id metadata attributes are allowlisted. Passwords, authenticators, shared secrets, arbitrary attributes and raw payloads are not returned. Replies are passively observed, not signature-verified. An absent reply during a sample does not establish a timeout or offline server. Requests/replies crossing sample boundaries may lack correlation; identifier reuse is marked ambiguous. This is a diagnostic live view, not a persistent audit log.

No PPPoE verbose logging, authentication tests, rates, quotas, WireOS or routing changes. The API uses the existing authenticated/CSRF-protected proxy and cancellation-managed dashboard request path. The UI makes no request before Start.

Validation: parser request/reply correlation, privacy, malformed/foreign packet rejection, bounded attributes and sandbox arguments, identifier reuse, activated-config endpoint selection and existing WireOS/Torch/PPP regressions. Fifty-three selected Go checks and frontend cancellation/filter tests passed. Browser Start/Stop/results/search/result filtering/tab-return checks passed. Private native tests confirmed real replies in a five-second bounded sample and cancellation in about one second; no subscriber identities are published.

The signed binary also includes the pending Quick Set, Ethernet/VLAN workspace visibility repair and Blank or listed PPPoE service-name selector from preceding releases. Installation via Updates → Check → Review & install briefly restarts dashboard/configuration-agent only and applies no subscriber/server policy. No PPPoE restart is included. No installation is performed by publication.

No private configuration, real subscriber records, credentials, signing keys or clone ISO is uploaded.
