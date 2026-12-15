# RADIUS Log HTTP method repair — v2026.12.15.2

The RADIUS Log frontend sends POST /api/radius-log/sample. The authenticated outer dashboard middleware omitted this exact endpoint from its POST allowlist. It returned plain-text HTTP405 before the registered JSON API handler could run, producing the browser error Unexpected token M / Method not allowed and no collected rows.

This release adds only the exact sample endpoint to that allowlist. It introduces no wildcard namespace and changes no collector, capture sandbox, live log controls or PPPoE configuration. Authentication and the existing JSON/CSRF checks remain required. Other methods, similarly prefixed endpoints and invented save routes remain denied.

Regression checks exercise the outer middleware with valid and invalid authentication, exact-path POST dispatch, unknown-sibling and appended-path rejection, and the real config proxy denial of missing/wrong CSRF and wrong methods. Earlier direct-agent and static-preview tests missed this middleware layer.

Install through Updates → Check → Review & install after approval. Only the dashboard/configuration-agent briefly restart under the existing signed updater. No PPPoE restart, RADIUS policy/rate/quota, firewall, WireOS or network change is included. Publication does not install the release.

No private configuration, subscriber records, credentials, signing keys or clone ISO is published.
