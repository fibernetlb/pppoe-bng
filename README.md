# PPPoE BNG updates

The v2026.12.17.4 update adds [optional sequential RADIUS authentication](SEQUENTIAL-RADIUS.md) to the [primary and backup server editor](MULTI-RADIUS.md). Each new login starts with the primary. Operators may allow the next server to approve a rejected or timed-out login. Read the suspension and accounting implications before enabling this option.

Installation leaves PPPoE services, rates, NetFlow and active authentication settings unchanged. Activation requires a separate review.

[Source changes from v2026.12.17.3](sequential-radius.patch)
