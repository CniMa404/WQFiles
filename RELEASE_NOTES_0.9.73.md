# WQ Files 0.9.73 — backup diagnostics and background sharing

Adds persistent backup diagnostics and an experimental background audio keepalive for Wi-Fi Sharing.

- request-list UI reload coalesced to at most once per second;
- `X-WQ-Quiet: 1` for high-volume automated requests;
- paginated `/api/list/` JSON directory listing;
- persistent backup diagnostics: session start/stop, previous-run marker,
  main-thread heartbeat stalls, slow reload timing and request count
  (`Documents/WQBackupDiagnostics.log`, `GET /api/diagnostics`);
- `GET /api/health` status JSON;
- optional background audio keepalive while the Wi-Fi sharing screen is open
  (self-signed builds only; the app still cannot auto-relaunch after a crash
  or reboot);
- test-only inode scanner worker floor for low-core CI runners;
- version bump to 0.9.73 (139).

See BACKUP_PATCH.md in this fork for details.
