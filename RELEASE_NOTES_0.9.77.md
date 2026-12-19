# WQ Files 0.9.77 — built-in HTML Preview and upstream 0.9.74/0.9.75 merged

Requires iOS 15.0 or later (Shortcuts actions: iOS 16). This is the CniMa404
backup-focused fork; the original app is by kolbicz.

## New: built-in HTML Preview

- Tap a `.html`, `.htm` or `.xhtml` file to open it in a built-in **WKWebView**
  instead of the text editor. HTML, CSS and JavaScript run, and relative scripts,
  styles, pictures and other resources in the same folder load.
- Use the reload button to run the page again. Share still sends the source
  file. The back/forward swipe gesture works inside the preview.
- Read-only: the preview does not change your HTML. **Open As → HTML Preview**
  is offered in the file viewer and in the folder long-press menu. After a page
  opens in the preview, go back and long-press the file → Open As → Text / Image
  to edit its source.
- The read grant covers the HTML file’s folder and all its subfolders (not only
  the one file). It does not inherit WQ Files’ access to other apps’ folders.
  For an HTML file at `/`, only that single file is readable. Cookies/local
  storage use a non-persistent website data store and disappear with the view.
- Navigation is restrained: a main frame may load only files inside the granted
  folder. A tapped http(s) link opens in the system browser; redirects, other
  schemes and files outside the folder are cancelled. Iframe resources stay
  available, and a page can still load network resources like a web page — only
  open HTML you trust. Media needs a user gesture and cannot autoplay into the
  app’s background audio session.
- This is a preview, not a full browser: `file://` fetch/XHR and ES-module imports
  may be blocked by WebKit origin rules; downloads and pop-up windows are not
  provided. Automatic preview is limited to HTML up to 16 MB (larger files can
  still be opened with Open As → HTML Preview). After a WebKit content-process
  crash the viewer auto-reloads once, then leaves Reload to the user.

## Merged from official WQ Files

The official upstream release notes are included as
`RELEASE_NOTES_UPSTREAM_0.9.74.md` and `RELEASE_NOTES_UPSTREAM_0.9.75.md`; the
fork’s own 0.9.74/0.9.75 notes remain for their history.

- **0.9.74:** search this folder or subfolders from the search field; search
  results as a folder with details, List/Icons, Thumbnails and Sort By; Copy
  several items; path suggestions while typing; Share Names/Paths; on-disk size
  for sparse files; iPhone Duo full-screen support; media controls no longer
  reopen WQ Files.
- **0.9.75:** Search Limit (1,000 / 10,000 / 100,000 / No Limit); Show in Folder;
  names, install state and icons work on the iOS 27.3 release; Delete works where
  Rename did; app-switcher icons stay loaded; TrollStore can install updates from
  the banner; tapping the active tab scrolls to the top; Apps menu, Quick Check
  layout and gap fixes.
- **Post-0.9.75 main:** multiple windows and several folders open at once (#121),
  SQLite databases take their `-wal` along for delete/import/restore, Cache Cleaner
  refuses overlapping folders, theme files are retained, faster sorting/filtering
  and chunked CSV blobs, smaller scan saves, plural forms and many translation fixes.
- Existing 0.9.73 features remain: Icons view, thumbnails, file kinds, selectable
  search results and read-only opens.

## Backup fork preserved

Backup diagnostics and `/api/health`, `/api/diagnostics`, `/api/list/`, the
`X-WQ-Quiet` automation header, background audio keepalive, fork-pointed update
links, request-history fixes, per-source-address auth lockout, ZIP and HTTP
hardening, Stop-aware gates, Dynamic Type heights and syntax-test stabilization
remain. All 44 translations are kept in sync, including the HTML Preview texts.

Version 0.9.77 / build 143.
