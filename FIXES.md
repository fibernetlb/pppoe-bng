# v2026.12.13.1 — VLAN editor identity repair

After applying a VLAN edit, the next edit could send the display label as the old
system-interface name. This caused “Only VLANs created by this dashboard can be
edited here,” even for an interface the dashboard had just edited successfully.
The editor now retains the actual interface name from the applied review.
Repeated name, label and VLAN-ID edits keep the correct identity. Ownership and
network-dependency checks remain in place.

## Install through Updates

On compatible BNGs, open **Updates → Check for updates → Review & install**.
This signed release replaces only `opt/isp-dashboard/isp-dashboard`. It restarts
the dashboard and configuration agent. It does not restart PPPoE, alter VLANs,
change subscriber settings, or include credentials or server configuration.
Compatibility: x86_64, kernel `6.8.0-149-generic`, with the integrated updater.
Installation remains an explicit operator action; publishing does not activate
the update on other BNGs.

Rollback: `sudo bng-update rollback --tag v2026.12.13.1`.

## Recovery for an empty panel after a clone installation

Some clone installs lacked `/var/log/accel-ppp`. The configuration agent's service
namespace could not start, preventing configuration lists and the Updates API
from loading. The separately signed `bng-repair-agent.py` asset provides a narrow
recovery path when the panel cannot start its agent. It declares the directory
through systemd, starts only the configuration agent, and preserves subscriber
configuration. It is **not automatically executed by the software update**.

On a machine with outbound DNS and HTTPS, download the helper and its signature:

```sh
curl -fL --proto '=https' --tlsv1.2 -o bng-repair-agent.py https://github.com/fibernetlb/pppoe-bng/releases/download/v2026.12.13.1/bng-repair-agent.py
curl -fL --proto '=https' --tlsv1.2 -o bng-repair-agent.sig https://github.com/fibernetlb/pppoe-bng/releases/download/v2026.12.13.1/bng-repair-agent.sig
openssl pkeyutl -verify -pubin -inkey /etc/bng-release/release-public.pem -rawin -in bng-repair-agent.py -sigfile bng-repair-agent.sig && sudo python3 ./bng-repair-agent.py check
```

After reviewing the check, verify again before applying:

```sh
openssl pkeyutl -verify -pubin -inkey /etc/bng-release/release-public.pem -rawin -in bng-repair-agent.py -sigfile bng-repair-agent.sig && sudo python3 ./bng-repair-agent.py apply
```

Helper rollback: `sudo python3 ./bng-repair-agent.py rollback`. This removes only
its unchanged, owned persistence drop-in. Existing log files are retained.
If the machine cannot reach its upstream gateway's Internet route, restore that
connectivity before attempting a GitHub download; DNS changes alone cannot fix
an unreachable upstream route.

## Validation

Seven editor regressions, twelve targeted Go tests, seven maintenance safety
checks, and the installed updater's signed-manifest/archive/review checks passed.
Two broader legacy flow/group tests failed identically in the unchanged baseline
under the unprivileged test environment; the candidate introduced no additional
failure in that broader selection. The private build did not modify production
executables or PPPoE configuration files.

The source patch and regression tests are published alongside these notes. The
patch updates both `web/app.js` and its `vlans.ts` source. For a source checkout,
run `node test-vlan-editor.cjs path/to/web/app.js`; the agent helper safety tests
run with `python3 test-agent-repair.py` without real service commands.
