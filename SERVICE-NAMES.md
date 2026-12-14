# Blank or listed PPPoE service names — v2026.12.14.4

Adds **Blank or listed names** to the individual PPPoE editor and common bulk Edit. Enter 1–16 distinct comma-separated names, each up to 64 plain characters. Example: `fiber,home,business`. Empty client Service-Name and the listed exact, case-sensitive names are accepted. Other nonempty names are rejected. Leading/trailing spaces around entries are trimmed when generating the configuration. Existing Any, Without a name and Specific name modes retain their behavior.

The generator writes one `service-name=fiber,home,business`, `accept-blank-service=1`, `accept-any-service=0` and `blank-service-only=0`. Existing installed PPPoE modules support this; no module, authentication, RADIUS, quota or session-ownership changes are needed.

Validation rejects empty entries, duplicates, unsupported characters, excess names and line/control-character injection. The table and sort key describe the mixed policy. Saving produces drafts; live server activation remains a separate review action and follows the existing activation/restart workflow. Installation itself changes no server policies and restarts no PPPoE units.

Includes the pending Quick Set and Ethernet/VLAN rendering repairs from v2026.12.14.3. Install through Updates → Check → Review & install after approval. The software update briefly restarts dashboard and configuration-agent only.

Validation: actual bundled frontend controls and validation; browser individual and bulk edit/review; 43 Go regressions including legacy-mode preservation and generator safety. Synthetic packet tests use a private network namespace and generated configuration: blank/fiber/home PADI and PADR succeed, wrong/Fiber PADI fail, and an unlisted PADR with valid cookie fails. Production executable, PPPoE module and all server configurations were unchanged during tests. Signed updater compatibility is verified before publication.

No private configuration, credentials, signing keys or clone ISO is included.
