#!/usr/bin/env python3
"""Static security/UX guards for the built-in WKWebView HTML Preview (0.9.78 base)."""
import plistlib
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class HTMLPreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (ROOT / "main.m").read_text(encoding="utf-8")
        cls.build = (ROOT / "build.sh").read_text(encoding="utf-8")
        start = cls.main.index("@implementation WQHTMLPreviewViewController")
        cls.preview = cls.main[start:cls.main.index("@end", start)]

    def test_wkwebview_uses_folder_scoped_read_access(self):
        for marker in ("#import <WebKit/WebKit.h>",
                       "@interface WQHTMLPreviewViewController : UIViewController <WKNavigationDelegate>",
                       "[WKWebView alloc] initWithFrame:CGRectZero configuration:configuration]",
                       "[fileURL URLByDeletingLastPathComponent]",
                       "[_webView loadFileURL:fileURL allowingReadAccessToURL:rootURL];",
                       "configuration.websiteDataStore = [WKWebsiteDataStore nonPersistentDataStore];",
                       "allowsContentJavaScript = YES;",
                       "@selector(reload:)", "@selector(share:)"):
            self.assertIn(marker, self.main)

    def test_navigation_is_restricted_to_folder_and_external_links_leave_app(self):
        for marker in ("decidePolicyForNavigationAction:",
                       "WKNavigationTypeLinkActivated", "WKNavigationActionPolicyCancel",
                       "if (navigationAction.targetFrame && !navigationAction.targetFrame.isMainFrame)",
                       "url.isFileURL", "URLByResolvingSymlinksInPath",
                       "[path isEqualToString:_readRootPath]", "[path hasPrefix:prefix]",
                       "[UIApplication.sharedApplication openURL:url options:@{} completionHandler:nil];"):
            self.assertIn(marker, self.preview, marker)
        self.assertNotIn('allowsArbitraryLoads', self.main)
        info = plistlib.loads((ROOT / "Info.plist").read_bytes())
        for key in ("NSAllowsArbitraryLoads", "NSAllowsArbitraryLoadsInWebContent",
                    "NSAllowsArbitraryLoadsForMedia"):
            self.assertNotIn(key, info)
        self.assertNotIn("allowFileAccessFromFileURLs", self.main)
        self.assertNotIn("allowUniversalAccessFromFileURLs", self.main)

    def test_root_html_does_not_grant_the_file_system(self):
        self.assertIn('if ([rootURL.path isEqualToString:@"/"]) rootURL = fileURL;', self.preview)
        self.assertIn('if ([rootURL.path isEqualToString:@"/"]) rootURL = fileURL;', self.main)

    def test_html_is_routed_and_open_as_stays_available(self):
        for marker in ("WQOpenHTML", "wq_is_html_name(path)",
                       '[extension isEqualToString:@"html"]',
                       '[extension isEqualToString:@"htm"]',
                       '[extension isEqualToString:@"xhtml"]',
                       "BOOL htmlAuto = mode == WQOpenAuto && wq_is_html_name(path);",
                       "if (htmlAuto) mode = WQOpenHTML;",
                       "if (m == WQOpenHTML) {"):
            self.assertIn(marker, self.main)
        self.assertGreaterEqual(self.main.count('WQLocalizedNullable(@"HTML Preview")'), 2)
        # source text editing stays reachable from the folder context menu
        self.assertIn("wq_open_file(strongSelf.navigationController, latest.path, ro, WQOpenText)", self.main)

    def test_bad_or_huge_html_is_bounded(self):
        self.assertIn("(unsigned long long)htmlStat.st_size > 16ULL * 1024 * 1024", self.main)
        self.assertIn("if (_contentProcessReloads == 0)", self.preview)
        self.assertIn("_contentProcessReloads = 1;", self.preview)
        self.assertIn("WKAudiovisualMediaTypeAll", self.preview)
        self.assertNotIn("WKAudiovisualMediaTypeNone", self.preview)

    def test_webkit_is_linked_in_app_and_host_checks(self):
        self.assertIn("-framework WebKit", self.build)
        for rel in ("tests/run_all_tests.sh", "tests/run_scan_ui_tests.sh"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("-framework WebKit", text, rel)
        self.assertIn("-framework AVFoundation", (ROOT / "tests/run_scan_ui_tests.sh").read_text(encoding="utf-8"))

    def test_all_locales_have_html_preview_and_reload(self):
        tables = sorted(ROOT.glob("*.lproj/Localizable.strings"))
        self.assertEqual(len(tables), 44)
        for table in tables:
            text = table.read_text(encoding="utf-8")
            self.assertIn('"HTML Preview" = ', text, table.parent.name)
            self.assertIn('"Reload" = ', text, table.parent.name)
            self.assertIn('"The HTML preview stopped unexpectedly. Reload it." = ', text, table.parent.name)
        zh = (ROOT / "zh-Hans.lproj/Localizable.strings").read_text(encoding="utf-8")
        self.assertIn('"HTML Preview" = "HTML 预览";', zh)
        self.assertIn('"Reload" = "重新加载";', zh)
        self.assertIn('"The HTML preview stopped unexpectedly. Reload it." = "HTML 预览意外停止。重新加载。";', zh)

    def test_preview_has_no_js_bridge_or_string_html_load(self):
        self.assertNotIn("userContentController", self.preview)
        self.assertNotIn("loadHTMLString:", self.preview)
        self.assertNotIn("WKURLSchemeHandler", self.preview)


if __name__ == "__main__":
    unittest.main()
