# WQ Files 0.9.74 — request-history and H3 memory/render fixes

Fixes the UI work behind the H3/H4 main-thread hang and memory-footprint findings.

- Request history callbacks now stay on the connection queue: lines are buffered
  (newest eight only) under a lock and at most ONE main-queue callback is
  scheduled per second. No per-request main-queue block, no reloadSections per
  request.
- Visible request cells are updated in place. Rows are inserted/deleted only
  while the eight-line history fills up; the Requests section is never reloaded
  as a whole.
- All sharing-screen table cells are now reusable. The status cell (stack,
  labels, QR view and constraints) is built once; UISwitch action objects,
  detail cells and request cells are reused; the QR session shares one
  CIContext; footer text is cached, and deferred footer reloads are generation
  checked. A stale timer after Stop/Start is ignored.
- /browse/ browser pages are capped at 5000 entries; larger folders show a
  message and should use /api/list/ or the app. This avoids constructing a
  hundreds-of-MB HTML page for huge folders.
- /api/list/ reuses a sorted directory snapshot while the folder's dev/inode/
  mtime/size are unchanged, so fetching many pages no longer re-enumerates and
  re-sorts the whole folder for every page.
- Stop sharing no longer reloads the table twice. Diagnostics keep their slow
  request-list update timing entry.
- Includes the 0.9.73 backup diagnostics, paginated listing, quiet automation
  header, background audio keepalive trial and local-network privacy declaration.
- Version bump to 0.9.74 (140).

See BACKUP_PATCH.md and CHANGELOG.md for details.
