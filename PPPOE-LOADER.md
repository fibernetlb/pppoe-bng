# v2026.12.13.3 — clone PPPoE module-loader repair

On a clone, activation could fail at **verify PPPoE readiness** because the
daemon exited while loading `libpppd_compat.so`. Its RUNPATH referenced a private
build directory absent from installation media. `libsigchld.so` was installed
but not found by the module loader. `libpppoe.so` likewise could not independently
resolve the installed `libvlan-mon.so` dependency.

The dashboard's service generator now sets this environment only for its PPPoE
daemon services:

```
Environment=LD_LIBRARY_PATH=/opt/accel-ppp/1.15.0/lib64/accel-ppp
```

This uses the existing root-owned installed library directory. It adds no global
loader configuration, installs no library, and leaves daemon/config arguments,
RADIUS settings and readiness/rollback checks intact.

## Install and retry

Use **Updates → Check for updates → Review & install** on a compatible x86_64 BNG
running kernel `6.8.0-149-generic`. The signed payload replaces only the dashboard
executable and restarts the dashboard and configuration agent. Installation does
not rewrite existing PPPoE units or restart/activate subscriber servers.

After installation, review and activate the affected PPPoE server again. That
action regenerates its unit with the installed library path. If applying to a
running server, its normal restart/disconnect warning still applies. Other
servers are not changed by a single-server activation.

The release includes the prior NAS Configuration page and VLAN editor repair.
The separately signed clone-agent recovery helper remains an optional tool and
is not automatically run. No credentials, configuration or private ISO are
included. Software rollback: `sudo bng-update rollback --tag v2026.12.13.3`.
Software rollback does not undo later, separately approved PPPoE activations.

## Validation

The isolated native test reproduced the exact loader failure with the original
environment. With the installed library path, all seven custom modules resolved
their dependencies, the daemon reported healthy statistics and its isolated
`fixture0` PPPoE interface was active. The test used a separate network namespace,
stopped its test daemon, and changed no production PPPoE configuration or service.
It did not test RADIUS authentication or end-to-end subscriber forwarding.

Twenty-one targeted Go tests passed, including successful activation, rollback,
the generated unit environment, shared RADIUS privacy and guarded updates.
Sixteen retained NAS UI checks, build and installed-updater signature/archive
checks also passed. Production binary/configuration hashes stayed unchanged.

`pppoe-module-loader.patch` applies to the previous release's dashboard source.
Copy `ppp_loader_test.go` into that source and run the corresponding Go tests.
`test-pppoe-module-loader.py` is an optional root-only isolated Linux test requiring
`unshare`, `ip` and the installed BNG software. It does not start a production
PPPoE unit. Public software releases remain immutable and require explicit
operator installation.
