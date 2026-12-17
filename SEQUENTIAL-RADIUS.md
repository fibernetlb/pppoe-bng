# Sequential RADIUS for PPPoE

## What changes

An operator can choose whether a new PPPoE login may be approved by any of several independent, trusted RADIUS servers. The default remains the original outage-only mode. Installing the software leaves the running primary, backups and sessions alone.

1. Open **PPPoE → RADIUS**. Keep the currently active primary as the first server.
2. Choose **Add backup**, enter a trusted server, enable it in the draft and save it. The list supports up to seven backups in order.
3. Select **Try backup after any rejection or timeout** and choose **Save settings**.
4. Choose **Review without restart**. Check the listed endpoints, service actions and policy. Apply only when ready for the change to affect new logins.

**Account suspensions must be enforced on every participating server.** The first server that approves a login wins. A backup may approve a user whose primary account is disabled, expired or has a different password. A valid primary acceptance stops the search. A challenge stays with its issuer. If no server approves, access is denied.

## Before activation

* Both the primary and backups need the same NAS source IP and identifier, authentication and accounting ports, NAS shared secret and CoA secret. Use only trusted servers authorized to process the same subscriber login. Each server must support signed responses including Message-Authenticator for authentication. PAP and CHAP are supported.
* Start from one active primary on each managed PPPoE daemon. Shared CoA must already work. Accounting-On must be off and accounting timeout must be zero. The controller checks the supported native module, the NAS processes, the original files and the previous transaction state.
* Maximum timeout is five seconds with up to three attempts. The combined request budget is at most 24 seconds. Three seconds and three attempts across two servers gives a maximum upstream wait of 18 seconds. A rejection advances immediately.
* Verify that backup users have the right rates and address pools. The accepting server supplies the new session's attributes. No user, password, quota or policy database is copied. NetFlow destinations stay unchanged. Independently managed servers do not automatically enforce a shared one-login or quota policy.

## What activation does

The signed update installs a single dashboard executable. The updater briefly restarts the dashboard and configuration agent. Installing alone creates no proxy service and does not reload PPPoE.

Applying the separate review starts a version-pinned local RADIUS proxy in primary-only mode. It tests the local listeners using signed status packets that never reach a RADIUS account. It snapshots the established RADIUS sessions, skips verified local users, and reloads only the connection settings of the existing PPPoE processes. It verifies process identities, reconciles sessions that left during the reload, checks the listeners again and verifies the owner-aware CoA relay before enabling fallback. The shared CoA relay restarts twice during this operation, so CoA may briefly need retransmission. No PPPoE stop, restart, forced disconnect or rate batch is issued.

Existing sessions keep their original RADIUS owner. For new logins the proxy records the accepting server before returning acceptance. It routes accounting Start, Interim and Stop only to that server and restores its original Class attributes. The relay requires a valid source, signature and one matching session owner before passing on a CoA or Disconnect. Unknown or ambiguous ownership fails closed. The original primary remains responsible for pre-existing RADIUS sessions.

## Recovery

Before the activation commit, errors trigger a configuration restore and PPPoE reload with the same processes. If any restoration is uncertain, the proxy stays available and the operation leaves a private transaction record. After the commit is attempted the proxy remains in place to support existing owners. To stop new backup attempts in an emergency run the following command as root.

    /opt/isp-dashboard/isp-dashboard --radius-sequential-disarm

New logins then use the primary alone. Both new primary logins and established backup users retain accounting ownership. Do not remove the proxy or downgrade to a native-only configuration while sessions depend on it. Changes to active upstreams, NAS identity, pinned component versions or a return to native mode require an owner-preserving migration. This release guards against editing those values in place.

## Test scope

Synthetic PAP and CHAP sessions run in private network and mount namespaces. Tests exercise rejection, timeout, challenge binding, verified accounting, CoA ownership, duplicate requests, disarm, process continuity, and a lost reload acknowledgement followed by rollback. The tests use simulated home servers. They do not establish that a particular production RADIUS account will authenticate.

## Source comparison

The patch uses LF for comparison with the previous release. To reproduce the tested source bytes after applying the patch, restore CRLF endings for `coa_relay.go`, `coa_relay_test.go`, `ppp_options.go`, `ppp_options.ts`, `ppp_radius_backups.ts`, `ppp_shared_apply.go`, `radius_log.go` and `web/app.js`. The signed updater installs the compiled software directly.
