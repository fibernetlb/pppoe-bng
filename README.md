# PPPoE Server BNG releases

Public signed software releases for the PPPoE/BNG dashboard. No GitHub token is required for downloads.

## Dashboard updates

The refreshed installation ISO includes an **Updates** sidebar tab. Use **Check for updates**, then **Review & install** to install a newer signed release. The tab shows progress and history; guarded rollback is available after a software update creates a backup.

Current release: [v2026.12.13.2](https://github.com/fibernetlb/pppoe-bng/releases/tag/v2026.12.13.2), x86_64, kernel `6.8.0-149-generic`.

This release adds the NAS Configuration sidebar page for the shared RADIUS NAS IP and NAS Identifier, and retains the repeated VLAN editor repair. NAS values are saved as drafts and require a separate activation review. See [NAS-CONFIGURATION.md](NAS-CONFIGURATION.md) for scope and validation. See [FIXES.md](FIXES.md) for the source patch, validation details and the separately signed recovery helper for clone installations with a missing configuration-agent log directory.

Fixes are distributed as immutable, versioned GitHub releases. Each compatible BNG can review and install the update independently. Publishing a release does not automatically update any server.

The update worker verifies the Ed25519 signature, SHA256 hashes, kernel ABI and software-file allowlist. Configuration, subscriber rates, quotas, pools, firewall rules and credentials are not update payload targets. Dashboard software updates restart the dashboard and configuration agent. Accel-PPP binary updates require separate explicit acknowledgement because they reconnect subscribers.

There is no unattended automatic installation timer. The BNG needs working outbound DNS and HTTPS connectivity to download releases.

## Command line

The refreshed ISO also includes `sudo bng-update check`, `sudo bng-update apply`, and `sudo bng-update rollback --tag RELEASE_TAG`.

## Private installation media

The clone ISO is delivered separately and must stay private because it contains the saved server configuration and credentials. Never upload the ISO, RADIUS secrets, local account files, GitHub tokens or Ed25519 signing private key to this repository.

## Release assets

Each software release includes `bng-manifest.json`, `bng-manifest.sig`, and `bng-software.tar.gz`. The signing key stays private on the build server; only its public verification key is in the ISO.

The optional maintenance helper has its own detached signature and must be verified separately before execution. It is not automatically executed by a normal dashboard software update.

The original v2026.12.11 ISO predates the dashboard update worker. Use the refreshed ISO for the integrated Updates tab.
