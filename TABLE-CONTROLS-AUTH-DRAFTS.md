# Table controls and authentication drafts — v2026.12.15.6

Data tables gain ascending/descending heading controls and a Find input below each column. Existing sorters and full column-filter rows in Online Users and Unlimited Traffic are retained without duplicates. Inputs, filters and row handlers remain in place across updates. Sorting only changes presentation: source model arrays, first-match group/rule priority and saved attributes are not reordered. Checkbox-only selection columns remain non-searchable.

New Find inputs filter the rows currently loaded in that table; they do not fetch unseen pages. Existing whole-list search and sorting retain their prior scope. The tooltip on new fields states the loaded-row scope. Numeric counters, natural interface names and compatible unit readings sort by magnitude, with unavailable values last. A clear empty-match row appears when appropriate. Filter text stays in page memory, without browser-storage writes or new API requests.

Controls are event-driven and process only visible tables. Mutation observation pauses while the page is hidden; there is no new polling. Header/filter rows stay together while scrolling. Existing sidebar, row colors, font choices, traffic refresh cadence and live-tool behavior are retained.

## PAP / CHAP choice — important limitation

PPPoE server editors, new-server defaults and bulk draft Edit gain Both / PAP only / CHAP only. Legacy records default to both. Old clients that omit the field preserve the saved selection. Saving defaults does not change running servers; Update all server drafts copies the saved protocol along with pools, DNS and threads and still does not activate it.

The installed Accel-PPP authentication handler list is populated by loaded modules at startup. Its reload has no PAP/CHAP runtime selector. This package does not alter that running code. Therefore an actual method change cannot be activated on the current build without restarting the selected server. The server review explicitly states the chosen method and restart requirement. No such activation is included here. A future runtime-selector upgrade would itself need a separately approved first activation.

## Verification and installation

69 selected Go checks passed, including protocol validation/generation, legacy-default compatibility, omitted-field preservation and unchanged server state during default saves. Six table utility checks and JavaScript syntax checks passed. Browser checks covered Interfaces, Ethernet, PPPoE, IP, RADIUS Log, Routes, Firewall, ASN Refresh, Online Users and Unlimited Traffic, including native sorters, duplicate prevention, refresh persistence and both selector locations. All six private native negotiation cases passed: Both accepts PAP and CHAP; each single-method configuration accepts its intended client and rejects the other. Native qualification used only synthetic private network/mount namespaces, with production files unchanged and no production PPPoE restarts.

Install through Updates → Check → Review & install after approval. The signed one-file package briefly restarts only dashboard/configuration-agent. It applies no server/default drafts and changes no live authentication, NAS/RADIUS settings, rates, quotas, firewall or CPU/NIC placement. The previously installed temporary PAP log and no-restart NAS connection reload remain included.
