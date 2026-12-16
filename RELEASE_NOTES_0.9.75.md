# WQ Files 0.9.75 — second deep-audit hardening

Follow-up to the H1/H2/H4 request-history fix and the H3 investigation.

- Request callbacks no longer capture the view controller. A small
  WQWebShareRequestBuffer holds the newest eight lines under a lock; only its
  weak-owner main-thread flush touches UIKit. This fixes the 0.9.74 regression
  where the last VC reference could be released on a connection thread and run
  UIViewController dealloc/UIKit cleanup off the main thread.
- Wi-Fi sharing password lockout is per source address: an unauthenticated LAN
  client can lock only its own address, not the owner/all other clients.
  A blocked address is refused before its password is looked at (no oracle
  and no way to keep guessing during its lockout). A correct password clears
  that address's failure state.
- HTTP header limit now applies to the header only. A legal header followed by
  upload body bytes in the same recv() is no longer a false 431.
- ZIP hardening:
  * temporary archive filename is short (archive.zip), so a valid 255-byte
    folder name no longer fails with ENAMETOOLONG; download name is separate;
  * archiving a folder that contains WQ Files' tmp directory excludes the
    active WQWeb-<UUID> temp directory using canonical real paths, so the ZIP
    cannot read its own growing archive;
  * if the finished temp archive cannot be opened/stat'ed, the client gets a
    500 response instead of a silently closed connection.
  * ZIP cancellation still treats EOF as "browser gone" on purpose, so closing
    a tab cancels a large build instead of filling storage. Clients that
    shutdown(SHUT_WR) and wait for the response are not supported.
- Stop-aware gates: queued /browse, /api/list and ZIP listing work cancels on
  Stop (short timed waits check _stopped); page construction aborts every 64
  items; the browse gate covers construction/encoding only and is released
  before socket send, so a slow-reading client cannot block other browsers.
- /browse's 5000-item cap now counts visible items after upload-staging names
  are filtered (can no longer be tripped by .wq-upload-* temp names).
- Dynamic Type: section 1/2 explicit row heights are scaled with
  UIFontMetrics; request rows (fixed 12 pt) keep 54 pt; the status/QR row stays
  automatic.
- WQSyntaxTests: big inputs are tokenized once per input (not per needle),
  the big blob is 120k chars, and generous wall-clock guards replace the old
  5 s sum that conflicted with the tokenizer's own 4 s limit. This fixes the
  deterministic-looking CI flaky failures in Runs 34/36/37 attempt 1.
- Additional broad fixes: restore listing diff uses sorted binary-search prefix
  checks (was O(changed dirs × all entries)); ZIP central-directory cap 64 MiB
  instead of 256 MiB; launch temp sweep skips items modified after launch.
- Version 0.9.75 / build 141.

See CHANGELOG.md and BACKUP_PATCH.md. H3's text-render/+890 MB attribution and
all real-device validation remain unproven until measured with Instruments on
the phone; this release claims only the code issues above.
