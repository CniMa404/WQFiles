# Backup-patched build (based on WQ Files 0.9.72 / 138)

This is a local fork for high-volume, read-only backups over Wi-Fi Sharing.

## Changes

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

## Example

```bash
curl -u wq:PASSWORD -H 'X-WQ-Quiet: 1' \
  'http://PHONE_IP:8080/api/list/telegram-data/account-.../postbox/media?offset=0&limit=1000'
```

The normal `/browse/` page and ZIP limits (4GB / 65535 entries) are
unchanged. Use the JSON listing or the Telegram index rather than /browse/
for very large folders.
