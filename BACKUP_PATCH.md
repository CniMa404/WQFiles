# Backup-patched build (based on upstream WQ Files 0.9.74–0.9.75 and later main fixes + backup fork; this build 0.9.78 / 144)

This is CniMa404's backup-focused fork for high-volume, read-only backups over Wi-Fi Sharing.

## Install via AltStore / SideStore source

Add this AltStore source URL in AltStore / SideStore:

`https://raw.githubusercontent.com/CniMa404/WQFiles/main/source.json`

The source lists **WQ Files 0.9.78 (144)** with download URL
`https://github.com/CniMa404/WQFiles/releases/download/v0.9.78/WQFiles.ipa`.
The app keeps bundle ID `cz.kolbi.wqfiles`, so it updates an existing WQ Files
installation in place. Use the same Apple ID to keep the App Group entitlement.
See `CHANGELOG.md` for the backup fork history. Official upstream 0.9.74/0.9.75 release notes are included as `RELEASE_NOTES_UPSTREAM_0.9.74.md` and `RELEASE_NOTES_UPSTREAM_0.9.75.md`; the fork’s own 0.9.74/0.9.75 notes stay for their history.

## What changed in 0.9.78 (update-cache and hard-link fixes)

- **Update banner cache is source-scoped.** The cached available version is saved
  with the update source URL. A cache from the other app with bundle id
  `cz.kolbi.wqfiles` (upstream vs fork) or from a pre-0.9.78 build is cleared; a
  stale banner is removed when the source no longer reports a newer version.
- **Hard-linked files count once in folder sizes.** The bulk and readdir readers
  use `ATTR_CMN_DEVID`+`ATTR_CMN_FILEID` / `st_dev`+`st_ino` to count an inode once
  across folders, and resumable checkpoints persist the seen set. This fixes a
  confirmed cause of inflated Telegram-style media folders. Sparse files still
  count their allocated blocks, not logical length.
- **Known limits:** APFS clones share blocks that per-file stat data cannot
  subtract; hidden/Trash contents count and sizes cache for ten minutes. A folder
  can therefore still show more than a Files app view. The 0.9.77 base, including
  HTML Preview, is retained. See `RELEASE_NOTES_0.9.78.md`; version 0.9.78 / 144.

## What changed in 0.9.77 (HTML Preview + upstream 0.9.74–0.9.75 merged)

- **Built-in HTML Preview** with WKWebView: `.html`, `.htm` and `.xhtml` open in a
  read-only preview with JavaScript; relative scripts, styles and images in the
  same folder load. Reload/Share buttons, non-persistent website data store. The
  read grant is the HTML file’s whole folder and subfolders (an HTML file at `/`
  grants only itself). HTML Preview is in the file viewer and folder long-press
  menus; to edit source after the preview, go back and long-press the file → Open
  As → Text / Image. Main-frame navigation is limited to files in that folder;
  tapped http(s) links go to the system browser; redirects/other schemes cancel.
  Media needs a gesture; auto-preview is capped at 16 MB and one automatic
  content-process crash reload is allowed. Not a full browser: file:// fetch/XHR
  and ES-module imports can be blocked; pop-up windows/downloads are not offered.
- Merged official upstream main: 0.9.74 (subfolder search, search results as
  folders, multi-select Copy, on-disk sizes, iPhone Duo), 0.9.75 (Search Limit,
  Show in Folder, iOS 27.3 fixes, TrollStore update banner, tab scroll, icon/menu
  fixes) and 26 later fixes (multiple windows, SQLite -wal handling, Cache Cleaner
  overlap rules, themes, faster sorting/CSV, plurals/translations).
- All backup-fork diagnostics, `/api/list/`, X-WQ-Quiet, audio keepalive, auth/ZIP
  and HTTP hardening remain. Updated all 44 localizations for HTML Preview, Reload
  and the bounded crash-reload message.
- Version 0.9.77 / 143; see RELEASE_NOTES_0.9.77.md.

## What changed in 0.9.76 (merged upstream 0.9.73)

- Merged original author WQ Files 0.9.73 (139): Icons view; picture/video
  thumbnails; file kinds in the list; select search results; read-only opens
  when iOS refuses saving; apps-scan UX; hotd0g setup prompt; system areas
  hidden without App Group; cache/Flow fixes; all new translations.
- All fork backup/Wi-Fi sharing fixes from 0.9.73–0.9.75 are preserved.
- Version 0.9.76 / 142; see RELEASE_NOTES_0.9.76.md.

## Earlier: 0.9.75 (second deep audit)

- Request buffer no longer captures the view controller (no off-main dealloc).
- Per-source-address auth lockout; blocked address refused before password check.
- Header limit counts the header only; ZIP temp filename short; active ZIP temp
  dir excluded from its own archive; missing final-file response fixed; EOF ZIP
  cancellation retained (half-close clients unsupported by design).
- Stop-aware gates; browse gate not held during socket send; item loop aborts
  on Stop; /browse cap counts filtered entries.
- Dynamic Type-scaled row heights; WQSyntaxTests made slow-runner stable.
- Broad hardening (found by the same round): WQAppsSupportListingDiff uses a
  sorted binary-search prefix check instead of O(changed dirs × all entries);
  ZIP central-directory allocation cap lowered from 256 MiB to 64 MiB; the
  launch temp sweep skips items modified after launch (no race with a new
  share/ZIP/upload temp dir).
- Version 0.9.75 / 141; see RELEASE_NOTES_0.9.75.md.

## Earlier: 0.9.74 (H3 / H4 memory and render remediation)

Upstream 0.9.72 hang logs were captured during 6-worker probe traffic. H1/H2/H4
main-thread samples are in the request-history block -> reloadSections path;
H3 is a neighbouring Core Animation/UILabel render event whose +890 MB
footprint jump has no allocation-stack attribution. The 0.9.72 backup patch
already added 1/s reload coalescing and the X-WQ-Quiet header; 0.9.73 added
diagnostics and the background audio trial. 0.9.74 removes section reloads
and per-request main-queue blocks entirely and reduces the suspected
shared-table churn. H3 still needs device Instruments/Allocations validation.

- Request callbacks run on connection queues, buffer the newest eight lines
  under a lock and schedule at most ONE main-thread flush per second. The main
  queue no longer receives one block per HTTP request.
- The Requests section is not reloaded. Visible request cells are updated in
  place; row insert/delete happens only while the eight-line history fills.
- Every sharing-screen cell uses reuse identifiers. The status cell (stack,
  labels, QR view and constraints) is created once; switches and detail cells
  are reused; the QR uses one process-wide CIContext; footer text is cached;
  deferred footer reloads are generation-checked; stopping is idempotent.
- /browse/ pages are capped at 5000 entries: bigger folders show a message
  pointing to /api/list/ or the app instead of building a hundreds-MB HTML
  page. /api/list/ caches its sorted snapshot while dev/inode/ctime/mtime
  (nanosecond) and size of the folder stay unchanged, so paging only slices the cached sorted names.
- Bounded listing concurrency (revised in 0.9.75): WQWebBrowseGate originally
  covered page build and send; 0.9.75 releases it before socket send so a slow
  reader cannot block other browsers. WQWebListingGate serialises raw directory
  reads; /api/list cache misses serialise on a dedicated lock and an error
  response is sent only after releasing it.
- Version 0.9.74 / 140; see RELEASE_NOTES_0.9.74.md and CHANGELOG.md.

## Earlier changes (0.9.73 and the first backup patch)


1. **Request-history UI is coalesced** in `WQWebShareViewController`:
   previously every served HTTP request immediately called
   `reloadSections:3`; now the request list is refreshed at most once per
   second, and only while the sharing screen is visible.
2. **Quiet automation header**: a request with `X-WQ-Quiet: 1` is served
   normally but is not put into the request-history list (no main-thread
   table reload). Basic authentication, Range requests and downloads are
   unchanged.
3. **Paginated JSON directory listing** (new, read-only):
   `GET /api/list/<shared-relative-path>?offset=0&limit=1000`.
   Response: `{"total":N,"offset":N,"limit":N,"names":[...]}`.
   Default limit 1000, maximum 5000; names are sorted with NSString
   `compare:` (deterministic Unicode order, not UTF-8 byte order) while the
   folder is unchanged. Upload staging names (`.wq-upload-*`) are filtered
   like on `/browse/`. GET and HEAD are supported. Limit <= 0 becomes 1000;
   duplicate parameters are last-wins; an offset past the end returns an empty
   `names` array with `offset == total`. The existing path resolution and
   shared-root checks are used. This avoids building the huge HTML
   `/browse/` page for directories with hundreds of thousands of items.
   Only names are returned (sizes/attributes are not stat'ed).
   On JSON encoding failure the API returns HTTP 500 (HTML error body from
   `respondError:`).
4. **Test-build CI compatibility** in `WQAccess.m`: when compiled with
   `WQ_ACCESS_TESTING`, the inode scanner uses at least two workers. The
   upstream `WQScanInodeCheckpointTests` gap-crash case blocks one worker on
   an inode and relies on a second worker to finish another range; a hosted
   runner that reports fewer than four CPUs selected one worker and timed out
   after 900 s. Production worker selection is unchanged.
5. **Persistent backup diagnostics** (0.9.73): sharing writes a small
   timestamped log to `Documents/WQBackupDiagnostics.log` (rotated at 2 MiB)
   and a session state file `Documents/WQBackupSession.txt`. It records
   session start/stop, slow request-list updates (>0.25 s), a 1-second
   main-thread heartbeat, main-thread stalls (>2 s) and recovery, plus a
   30-second running status snapshot with request count. If a previous
   state file still says `RUNNING` (no clean `STOPPED`), the next session
   records that it did not end cleanly. This catches the evidence that the
   in-memory WQ Log loses on a kill. It cannot record a SIGKILL itself.
   GET `/api/diagnostics` returns this log; GET `/api/health` returns version,
   uptime, request count, main-heartbeat age, audio state and log size.
6. **Background keepalive (self-signed trial)**: Info.plist now has
   `UIBackgroundModes = audio`. Starting a sharing session sets an
   AVAudioSession playback category and plays a generated silent 1-second
   WAV in an infinite loop. The old stop-on-`UIApplicationDidEnterBackground`
   observer was removed. This may let Wi-Fi Sharing continue while the app is
   in the background or screen is locked; it is an OS-policy workaround and
   must be validated on the device. It cannot make iOS relaunch the app after
   a crash, respring or reboot. Starting/stopping sharing starts/stops the
   audio and diagnostic session; normal Done still stops sharing. The audio
   session uses `MixWithOthers` and listens for interruption-ended with
   `ShouldResume` to try to restart the silent player.
7. **Version at 0.9.74**: Info.plist was 0.9.74 (build 140); Release Notes include
   `RELEASE_NOTES_0.9.74.md` (0.9.73 notes are kept in history).

## Example

```bash
curl -u wq:PASSWORD -H 'X-WQ-Quiet: 1' \
  'http://PHONE_IP:8080/api/list/telegram-data/account-.../postbox/media?offset=0&limit=1000'
```

The normal `/browse/` page and ZIP limits (4GB / 65535 entries) are
unchanged. Use the JSON listing or the Telegram index rather than /browse/
for very large folders.
