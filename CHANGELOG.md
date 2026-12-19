# Changelog — CniMa404 backup fork

This fork started from WQ Files 0.9.72 (138) by kolbicz; 0.9.76 merged upstream
0.9.73 (139); 0.9.77 merged upstream 0.9.74, 0.9.75 and the post-0.9.75 main
fixes; 0.9.78 adds the update-cache and hard-link size fixes. Official upstream release notes are included as
RELEASE_NOTES_UPSTREAM_0.9.74.md and .75.md; the fork’s own 0.9.74/0.9.75 notes
remain for their history. This file records the backup-fork changes in addition
to those files.


## 0.9.78 — 144 (2026-12-20)

- **Fixed update banner cache crossing sources:** `WQUpdateAvailable` is stored
  with its update source URL (`WQUpdateAvailableSource`), an old or foreign cache
  is removed, and a stale banner is cleared when the fetched version is no longer
  newer. Both start-screen designs accept a nil/empty version to remove the
  banner. This prevents a fork-era 0.9.76 cache from showing after installing
  official 0.9.75 (the official source has never listed 0.9.76).
- **Fixed hard-link double counting in on-disk sizes:** `wq_measure_tree` and the
  resumable walk now pass a shared `seenLinks` set; `getattrlistbulk` requests
  DEVID/FILEID/LINKCOUNT and parses them in documented order, while the stat
  fallback uses `st_dev`/`st_ino`; a regular-file inode is counted once across
  folders. Resumable checkpoints persist the set; pre-0.9.78 checkpoints are
  measured again. Link keys from a partial bulk pass are provisional and are
  discarded if that pass fails before readdir starts the folder again. Added
  hard-link fixtures for all readers and the resumable walk.
- Clarified limits: APFS clone shared blocks, hidden/Trash contents and the
  ten-minute folder-size cache still mean the displayed “On Disk” total can be
  higher than a Files app view. 0.9.77 HTML Preview + upstream merge are retained.
- Build record: GitHub Actions Run #86 — Success, build commit 28ddf39ce6843ebed875b61c147e9149e4fa30da
  (https://github.com/CniMa404/WQFiles/actions/runs/50517547207). WQFiles.ipa
  4,252,693 bytes sha256 8ff6e47b75f33759af9ac5eb0455214b6fbf6ee3b85e2e0c7aceb553341ef580;
  artifact ZIP 4,224,363 bytes sha256 ccf19515fd48b21a8dbe6a0bad913a761cf1aa5a6e520aac4ec8c9e40f2f1345.
- Compile verification: Run #86 succeeded after the r6-size review fixed provisional
  bulk-phase link keys. The macOS preflight built the app, checked the update-cache
  and hard-link markers, ran the host regression suites and uploaded the IPA artifact.

## 0.9.77 — 143 (2026-12-19)

- **New: built-in HTML Preview** using iOS WKWebView. `.html`, `.htm` and `.xhtml`
  files open in a read-only preview with JavaScript enabled; relative scripts,
  styles and images in the same directory load. Reload and Share buttons;
  non-persistent website data store. Read access is the HTML file’s whole folder
  and subfolders (an HTML at `/` grants only itself). **Open As → HTML Preview**
  is in the file viewer and folder long-press menus; after the preview, go back and
  long-press the file → Open As → Text / Image to edit its source.
- **HTML Preview hardening (post-audit):** main-frame navigation is limited to
  files inside the granted folder; tapped http(s) links open in the system browser;
  redirects, other schemes and outside files are cancelled. Media needs a user
  gesture (no autoplay into the background audio session). Auto-preview is capped
  at 16 MB; one automatic reload after a WebKit content-process crash, then only
  the Reload button can retry.
- **Merged official upstream main** through the post-0.9.75 fixes: 0.9.74
  (subfolder search, search results as folders, multi-select Copy, path
  suggestions, on-disk sizes, iPhone Duo), 0.9.75 (Search Limit, Show in Folder,
  iOS 27.3 app names/icons and Delete fix, TrollStore update banner, tab scroll,
  app icon/menu/Quick Check fixes) and 26 later commits (multiple windows, SQLite
  -wal handling, Cache Cleaner overlap rules, theme files, sorting, CSV, plurals,
  translations, access-route fixes). Official upstream 0.9.74/0.9.75 notes are
  included as RELEASE_NOTES_UPSTREAM_0.9.74.md and .75.md; the fork’s own
  0.9.74/0.9.75 notes remain for their history.
- Preserved all backup-fork features and hardening: diagnostics, `/api/list/` and
  X-WQ-Quiet, background audio keepalive, request history, per-address auth,
  HTTP/ZIP hardening, Stop-aware gates, test worker floor and custom documentation.
- Updated all 44 `Localizable.strings` with HTML Preview, Reload and the bounded
  crash-reload message; added tests/test_html_preview.py security guards.
- Version 0.9.77 / build 143. RELEASE_NOTES_0.9.77.md covers the combined release.
- Build record: GitHub Actions Run #69 — Success, build commit be4523d52e7b17fa8eb706e595d1e1c4163ece1b
  (https://github.com/CniMa404/WQFiles/actions/runs/50506492847). WQFiles.ipa
  4,250,667 bytes sha256 e08376d915843c08d9544f1ac0412793e3655f0bae4dd07218ce304c710b8688;
  artifact ZIP 4,222,336 bytes sha256 65042f4264ea92c76347efcd1a38a58d94e9d50cfd800bc465bc391a8da6082d.
- Compile verification: Run #69 succeeded with post-audit hardening present. Host preflight
  passed 77 Python tests (1 skipped), all-language localization runtime, browser UI regression,
  strict iOS arm64 syntax/link checks and IPA upload.

## 0.9.76 — 142 (2026-12-16)

- Merged upstream WQ Files 0.9.73 (139) into the backup fork.
  Upstream features: List/Icons folder views; picture and video thumbnails;
  file-kind labels; selecting search results for move/delete; read-only opens
  when iOS refuses saving (#101); Apps scan/open UX (#109); hotd0g setup prompt
  (#107); System Data/System Groups hidden without App Group (#103); scan-date,
  custom-cache count and Flow wave fixes; new translations.
- Preserved all backup fork changes: diagnostics, quiet header, paginated
  /api/list, background audio keepalive, request-history fixes, per-address
  auth, ZIP hardening, HTTP header accounting, Dynamic Type, and CI guards.
- Version 0.9.76 / 142.
- Round-3 audit follow-up (docs/tests only; binary unchanged): corrected BACKUP_PATCH/README stale 0.9.75 references to 0.9.76; normalized CHANGELOG line endings; added tests/test_round3_smoke.py (release metadata, docs, upstream-feature and fork-hardening guards, optional IPA checks).
- Build record: GitHub Actions Run #51 — Success, build commit a705835
  (https://github.com/CniMa404/WQFiles/actions/runs/49803097906),
  outer artifact sha256 98a682e1561e1e0aca4081c2d5931067a232bf51c562a8cfe3d32a7004d6b49f;
  WQFiles.ipa 4,027,185 bytes sha256 c9f408ed629d9b156d2d372077fd6baaf5f8461f8e5c82e6bbcdd45ee599621d.

## 0.9.75 — 141 (2026-12-16)

- Round-2 deep audit follow-up: WQWebShareRequestBuffer decouples connection
  threads from the view controller (no off-main UIViewController dealloc).
- Auth lockout is per source address; blocked address gets 429 before password
  verification (owner/other addresses unaffected; correct password clears own).
- Header limit ignores already-received body bytes; fixes false 431 for PUT.
- ZIP: short internal archive filename for long folder names; canonical-path
  exclusion of active WQWeb temp dir from its own archive; 500 response on
  final open/fstat failure; EOF still cancels abandoned builds (half-close
  clients unsupported by design).
- Stop-aware gates + abort during page item loop; browse gate no longer held
  across socket send (slow clients cannot block all browsers).
- /browse cap counts after staging filter; Dynamic Type scaled row heights.
- WQSyntaxTests stable on slow CI: tokenize big inputs once, 120k blob,
  20s/10s guards.
- Broad hardening: listing-diff sorted prefix binary search (no O(n²)); ZIP
  central directory allocation cap 256 MiB -> 64 MiB; launch temp sweep skips
  items modified after launch (avoid racing new session temp dirs).
- Version 0.9.75 / 141.
- Root "/" share: isInsideShared no longer builds a "//" prefix; files/list under / work.
- Build record: GitHub Actions Run #42 — Success, final main commit 68d893d
  (https://github.com/CniMa404/WQFiles/actions/runs/49787785167),
  outer artifact sha256 f14d0a32959d3ee9768f0e2ae09a110c3d5dc84e2222a7aadf7e90f8369c41bc;
  WQFiles.ipa 4,001,118 bytes sha256 4a112c6e60bdebeb8d8a28c6055a10c66289c973b888aa44eaaba29da9a786e1.

## 0.9.74 — 140 (2026-12-16)

- H1/H2/H4 follow-up (proven request-history reload path): requestHandler is
  called from connection queues and buffers at most eight lines under a lock;
  one main callback per second. The share screen updates only the visible
  request cells in place (never reloadSections:3 per request; rows inserted or
  deleted only while history fills).
- H3 is a neighbouring CA/UILabel rendering observation whose +890 MB footprint
  jump is not proven by allocation stacks. Removing per-request reloads and
  reusing cells/status views aim at the likely shared-table amplifier; device
  Instruments/Allocations re-test is still required before claiming H3 fixed.
- Sharing table cells all use dequeue/reuse identifiers; status stack, labels,
  QR view and constraints built once; QR shares one Core Image context; footer
  string cached; deferred footer reloads generation-checked; stop is idempotent.
- /browse browser pages capped at 5000 entries (larger folders link to /api/list/
  or the app), reducing a real hundreds-MB HTML allocation risk.
- /api/list reuses a sorted snapshot for unchanged directories (dev/inode/ctime/
  mtime nanosecond + size signature); no full re-list + re-sort for every page.
- Static regression tests updated for in-place updates, coalescing, cell reuse,
  footers, page cap and list snapshot. Version 0.9.74 / 140.
- Final Release build: GitHub Actions Run #36 attempt 2 — Success, commit c1cfcd9
  (https://github.com/CniMa404/WQFiles/actions/runs/49778122662), outer artifact
  sha256 bbf71fe3acdaa203a17e85b8a60d085c3d8a5c60c19e282570dab0ae4e13cc6c;
  WQFiles.ipa 3,996,591 bytes sha256 86257328971e668d35dd5b468c8e9be07caedbf5b228fb5557df5cc44744fbfd.
  Run #31 initial build (b90e6db, 594c8255…, 3,996,404 bytes) was superseded after
  the release notes were made build-agnostic so the embedded copy matches main.

## 0.9.73 — 139 (2026-12-16)

- Persistent backup diagnostics in Documents:
  `WQBackupDiagnostics.log` (2 MiB rotation), `WQBackupSession.txt`.
- Logs session start/stop, previous unclean session marker, slow request-list
  reloads, 1-second main-thread heartbeat, >2 s main-thread stall/recovery,
  30-second status snapshot and authenticated request count.
- New authenticated endpoints: `GET /api/health`, `GET /api/diagnostics`.
- Experimental background audio keepalive: `UIBackgroundModes=audio`, silent
  1-second WAV on an AVAudioSession Playback+MixWithOthers session, interruption
  resume attempt. Removed stop-on-background observer. Device validation is
  required; iOS still does not auto-relaunch after a crash or reboot.
- 44 localization tables: updated footer copy translated for all languages
  (old upstream translations restored before updating the new sentence).
- AVFoundation added to app and test link commands; test-only inode scanner
  worker floor (2) fixes upstream WQScanInodeCheckpointTests on low-core CI.
- Version 0.9.73 / 139; RELEASE_NOTES_0.9.73.md.
- In-app Check for Updates, release/website links and docs source URL now point at the CniMa404 fork instead of upstream.
- source.json appPermissions.privacy declares NSLocalNetworkUsageDescription (local network permission used by Wi-Fi Sharing).
- AltStore source.json points at this fork's GitHub Release asset
  (https://github.com/CniMa404/WQFiles/releases/tag/v0.9.73).
- Final clean source commit 56103ec: GitHub Actions Run #15 success
  (https://github.com/CniMa404/WQFiles/actions/runs/49746951382).
  Earlier Run #9 (https://github.com/CniMa404/WQFiles/actions/runs/49736935548)
  built the same code through the temporary overlay before source promotion.
- Update-link/privacy follow-up: in-app update URLs, website links and docs now point at the fork;
  source.json declares NSLocalNetworkUsageDescription; WQUI.h guards an iOS 26-only symbol for older SDKs.
  Run #21 success (https://github.com/CniMa404/WQFiles/actions/runs/49760563234) on the
  macos-15-intel hosted pool (macos-26/idle queue capacity was unavailable), building commit
  c3998ef. Release asset replaced with the resulting WQFiles.ipa: 3,991,711 bytes,
  sha256 88f39c7e70f711760f33876c594d4c49cd6539e56501ee379411cf91778bafb6.
  The earlier 809d3405... IPA built by Run #9 was superseded.

## 0.9.72 backup patch — 138 (2026-12-16, internal build; commit f0b1c2b)

- Request-list UI updates coalesced to at most 1 per second (only while view is
  visible); removed per-request `reloadSections`.
- `X-WQ-Quiet: 1` header skips request-history UI updates for GET/HEAD and
  successful uploads.
- `GET /api/list/<path>?offset=&limit=` paginated JSON names listing (default
  1000, max 5000, staging-name filter, virtual root support, 500 on JSON error).
- Test-only inode scanner worker floor for hosted CI runners.
- docs: BACKUP_PATCH.md, RELEASE_NOTES_0.9.72 history remains upstream.
- Build record: Run #6 success (https://github.com/CniMa404/WQFiles/actions/runs/49730410266).
