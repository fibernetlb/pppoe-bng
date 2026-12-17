# RADIUS Apply and CoA readiness repair

During sequential RADIUS activation, the CoA relay successfully wrote its readiness receipt. The configuration agent then tried to inspect the relay through another process's executable link under `/proc`. The two systemd services use different groups, so the kernel denied that access and the transaction rolled back.

The relay now includes its own executable SHA-256 in its private readiness receipt. The configuration agent verifies the relay's service PID, process start time, build hash and reviewed ownership filters before enabling fallback. The relay must also successfully contact the session ownership socket to write its receipt.

The apply dialog now shows progress as soon as the confirmation is submitted and displays the returned error on failure. The RADIUS backup table distinguishes applied hosts from drafts awaiting review.

Install with the signed dashboard updater. Open **PPPoE → RADIUS**, choose **Review without restart**, and verify the saved primary and backup order in the review. Applying reloads the RADIUS configuration of the running PPPoE services. Existing subscriber rates are preserved. See [sequential RADIUS setup and recovery](SEQUENTIAL-RADIUS.md) for the fallback behavior and recovery procedure.
