# WQ Files 0.9.78 — update-banner and folder-size correctness fixes

Requires iOS 15.0 or later (Shortcuts actions: iOS 16). This is the CniMa404
backup-focused fork; the original app is by kolbicz.

This release fixes two correctness problems found in the 0.9.77 audit of the
official code. It keeps all 0.9.77 features, including the built-in WKWebView
HTML Preview and the merged upstream 0.9.74/0.9.75/post-0.9.75 changes.

## Fixed: an old update banner from another install

- The update cache is now tied to the update source URL. A cached version left
  by the other app sharing bundle id `cz.kolbi.wqfiles` (upstream vs this fork)
  is ignored and removed instead of being shown as “available”.
- A cache written before 0.9.78 (which did not record its source) is cleared. If
  its source changed, the check runs now rather than waiting out the old interval.
- When a check finds that the latest version is no longer newer, the saved
  “available” version is removed and an already visible banner is cleared. This
  includes the case where 0.9.76 was cached during a previous fork install and the
  official 0.9.75 app is installed over it: official never published 0.9.76.
- Both start-screen designs now handle a cleared banner correctly.

## Fixed: hard links inflated folder sizes

- Folder/App/Cache Clearer measurements now count a hard-linked inode once:
  every regular file is checked by device and file id (`ATTR_CMN_DEVID` +
  `ATTR_CMN_FILEID`, or `st_dev` + `st_ino` in the stat fallback) and its
  allocated blocks are added only for the first name seen in the measurement.
- Both the `getattrlistbulk` path and the `readdir`/`stat` fallback do this.
  Resumable measurements save the seen-link set in their checkpoint, and a
  checkpoint from 0.9.77 or earlier is measured afresh to avoid mixing rules.
  Link keys found during a provisional bulk pass are committed only when the
  final directory total is committed; a mid-directory bulk failure discards them
  before readdir starts the folder again.
- This is still the space-on-disk measurement from 0.9.74 (`st_blocks` or
  `ATTR_FILE_ALLOCSIZE`), not logical length. Sparse files stay correct.

## Limits that remain (not regressions)

- APFS clones share physical blocks but each clone reports the full allocated
  size; per-file stat data cannot tell how much is shared. A folder with clones
  can therefore still read higher than the space actually freed by deleting it.
- Hidden files and Trash contents inside the measured folder are included, and
  folder sizes are cached for ten minutes; pull to refresh after external changes.
- The official update badge can still be stale until this fixed build is
  installed. A clean install of official 0.9.75 cannot fetch 0.9.76 from the
  official source (which lists only 0.9.75).

## 0.9.77 base, retained

- Built-in HTML Preview in WKWebView for `.html`, `.htm` and `.xhtml`; read-only
  with JS, same-folder assets, Reload, Share, folder-scoped navigation and a
  non-persistent data store; automatic preview capped at 16 MB.
- Upstream WQ Files 0.9.74, 0.9.75 and the 26 later main fixes through `cade48a`.
- Backup diagnostics, `/api/health`, `/api/diagnostics`, `/api/list/`, X-WQ-Quiet,
  background audio keepalive, per-source auth lockout, Stop-aware gates and HTTP/
  ZIP hardening; all 44 translations are in sync.

Version 0.9.78 / build 144.
