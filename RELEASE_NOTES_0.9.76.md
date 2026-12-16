# WQ Files 0.9.76 — upstream 0.9.73 features merged into the backup fork

This backup-fork build now includes the original author's WQ Files 0.9.73
feature update, with all backup/Wi-Fi-sharing hardening preserved.

## From upstream 0.9.73

- **Icons view:** in any folder, ••• > List or Icons. Icons is a grid of tiles
  with the same tap, long-press menu and Select as the list.
- **Thumbnails:** pictures and videos show previews in the list, grid and
  search results. Pictures over 40 MB keep their icon.
- **File kinds:** the list shows each file's kind between size and date.
- **Select search results:** select results in Search Inside Folders and Largest
  Files, then move or delete several at once.
- **Read-only opens (#101):** files iOS won't let you save now open read-only
  instead of failing only when you tap Save.
- Apps during a scan (#109), automatic hotd0g setup prompt (#107), System Data
  and System Groups hidden without an App Group (#103), scan-date display,
  custom cache-target count, Flow wave memory fix, and all new translations.

## Backup fork preserved

Backup diagnostics and `/api/health`, `/api/diagnostics`, `/api/list/`,
`X-WQ-Quiet` automation, background audio keepalive, fork-pointed update links,
request-history fixes, per-source-address auth lockout, ZIP and HTTP hardening,
Stop-aware gates, Dynamic Type heights and CI syntax-test stabilization remain.

Version 0.9.76 / 142.
H3 validation on a real device with Instruments/Allocations is still pending;
this release does not claim H3 fixed.
