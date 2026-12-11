# PPPoE Server BNG releases

Private software-update repository for the cloned PPPoE/BNG installation.

The private installation ISO is delivered separately. Do not upload the ISO,
server configuration, RADIUS secrets, local account files, GitHub tokens or
the Ed25519 signing private key to this repository.

## Installed update client

The clone includes:
- /usr/local/sbin/bng-update
- /etc/bng-release/github.json pointing to fibernetlb/pppoe-bng
- an Ed25519 public key for verifying release manifests

Check a release with sudo bng-update check. Apply it with sudo bng-update apply.
The apply command shows its file/service plan and requires a typed confirmation.
Dashboard-only releases restart the dashboard. Accel-PPP binary releases require
--allow-session-reconnects, and their restart plan reconnects subscribers.
Configuration, pools, RADIUS policies, quotas and firewall rules are not payload
targets. There is no automatic update timer.

For this private repository, the installed machine needs a GitHub token with
Contents: read access. Store it in /etc/bng-release/github-token owned by root
with mode 0600, or provide GITHUB_TOKEN in the command environment. Do not
paste tokens into issues, release notes or commit files.

## Building a release on the BNG build machine

python3 build-release.py --tag vYYYY.MM.DD   --source /   --key /private/path/release-signing-key.pem   --out /private/path/release-output

The default payload is the installed dashboard executable. Use --include-accel
only for a separately tested Accel-PPP binary update.

Upload these three files to the matching published GitHub release:
- bng-manifest.json
- bng-manifest.sig
- bng-software.tar.gz

The updater validates the signature, kernel ABI, file allowlist and SHA256
digests. A failed service-health check restores the previous executable.
bng-update rollback --tag VERSION restores an unchanged update from its backup.

The original release signing key is retained separately on the source server.
Back it up privately before decommissioning that machine. A public key alone
cannot sign future updates.

## Installation

See INSTALL.txt for offline clone installation, NIC mapping and duplicate-IP
precautions. The repository is now created; the older printed ISO guide may
still call it a proposed repository.
