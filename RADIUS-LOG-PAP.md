# Temporary PAP inspection — v2026.12.15.5

RADIUS Log gains Method and PAP password columns. The ordinary view identifies PAP/CHAP/MS-CHAP/EAP when possible and never decodes or returns passwords. A separate Show PAP passwords · 60s control requires a warning acknowledgement and then Start live log. This capability can expose subscriber credentials to the dashboard viewer: use it only for authorized troubleshooting. A direct HTTPS dashboard connection is required; HTTP password-inspection requests are rejected.

The existing authenticated, CSRF-protected, restricted five-second capture remains limited to configured live IPv4 NAS/RADIUS endpoints. The backend loads matching secrets only for explicit PAP inspection; NAS shared secrets never enter JSON or command arguments. CHAP/MS-CHAP/EAP do not transmit a recoverable password. Ambiguous methods, duplicate PAP attributes, invalid encodings and missing/conflicting endpoint secrets are not decoded. Decoded PAP text and an Access-Reject do not prove the rejection reason or a correct password.

Password display is off by default. It uses page memory only, without disk logs, browser storage or exports, and clears on Stop, expiry, leaving/hiding the page, capture errors, or disabling the control. Responses are no-store. At most 500 rows remain in page memory, and metadata may remain after passwords clear. Sampling remains manual and stops when the page is hidden. This feature does not change PPP authentication methods or subscriber passwords.

## Verification

64 selected Go checks passed, including multiblock/UTF-8/empty PAP vectors, default privacy, unsupported methods, malformed input, endpoint-secret JSON privacy and HTTPS enforcement. Seven frontend checks passed for opt-in, rejected warnings, timeout, cleanup, stale responses and errors. An isolated native PPPoE fixture generated two PAP logins; decoded values matched only its fictional test credentials and the ordinary parser hid both. No production subscriber password was captured during qualification. The signed updater verified the one-file archive and dashboard-only restart plan. The existing NAS no-restart update remains included.

Install through the signed Updates flow. Only dashboard and configuration-agent restart; PPPoE servers, NAS/RADIUS settings, rates, quotas, firewall and network/CPU tuning stay unchanged. Installation starts no capture and leaves password display disabled.
