# Nexus login-source evidence

The BNG exposes `GET /nexus-api/v1/sources` when Nexus telemetry is enabled. It uses the existing Nexus HTTPS, dedicated API credentials and allowed source address. It rejects request bodies and query parameters. The existing counters API keeps its schema and instance range.

The response uses schema 2 and lists instances 1 through 38 in order. A configured `target` is an optional hint. `local` lists active local-auth markers, and `radius` lists active sequential RADIUS session owners. The BNG checks both lists against a fresh counter snapshot. Empty arrays indicate unavailable or absent evidence. Nexus can report a conflict when it receives independent evidence from both sources for a session.

The evidence request never starts PPPoE counter collection. Formatting, field counts and the response size are bounded. The API exposes display fields only and has no write operations. Nexus uses the result for the login-source display.

Install the signed BNG update on the NAS and the corresponding Nexus update on the collector. The BNG updater briefly restarts the dashboard and configuration agent.
