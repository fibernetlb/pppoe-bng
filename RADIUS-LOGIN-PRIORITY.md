# RADIUS login priority

Open **PPPoE → RADIUS**, save the new primary and backup order, then choose **Review without restart**. The review compares the active and proposed order. Select **Apply RADIUS priority** after reading the confirmation. The **Applied primary** field shows the active primary after a successful change.

This action accepts a reorder of the same enabled peers. The NAS identity, shared credentials, ports, timeout and retry budget must match the active proxy. Adding or removing an owner or changing connection identity requires a separate migration.

Applying the order briefly restarts the version-pinned RADIUS proxy. Requests in flight may retry. PPPoE processes keep running and existing sessions retain their RADIUS accounting and CoA owners. The same NetFlow collectors remain active. Revert by restoring and reviewing the previous order.
