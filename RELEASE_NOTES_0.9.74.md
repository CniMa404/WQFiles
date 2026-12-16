# WQ Files 0.9.74 — request-history and H3 memory/render fixes

Targets the proven request-history reload storm behind H1/H2/H4 and the suspected
shared-table/cell churn adjacent to H3. H3's text-render cost and +890 MB
footprint are not proven to be one cause; device Instruments/Allocations
validation is still required.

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
  checked so an older toggle timer cannot override a newer toggle.
- /browse/ browser pages are capped at 5000 entries; larger folders show a
  message and should use /api/list/ or the app. This avoids constructing a
  hundreds-of-MB HTML page for huge folders.
- /api/list/ reuses a sorted directory snapshot while the folder's dev/inode/
  mtime/ctime/size are unchanged, so fetching many pages no longer re-enumerates
  and re-sorts the whole folder for every page. Concurrent pages share a
  snapshot; cache misses are serialised; an error response never holds the lock.
- Stop sharing no longer reloads the table twice. Diagnostics keep their slow
  request-list update timing entry.
- Includes the 0.9.73 backup diagnostics, paginated listing, quiet automation
  header, background audio keepalive trial and local-network privacy declaration.
- Bounded listing concurrency: one large browser page at a time; raw directory
  reads serialised; share-screen request rows have fixed heights.
- Version bump to 0.9.74 (140).
- Built by GitHub Actions Run #31 — Success (commit b90e6db); WQFiles.ipa
  3,996,404 bytes, sha256 594c82558322921800b67e598a9bd120496a4e310bc334d32e0bc63a1b65e1b6.

See BACKUP_PATCH.md and CHANGELOG.md for details.
