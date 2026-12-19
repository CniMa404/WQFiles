#!/usr/bin/env python3
"""Static safety/UX guards for the built-in WKWebView HTML Preview (0.9.77)."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class HTMLPreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (ROOT / "main.m").read_text(encoding="utf-8")
        cls.build = (ROOT / "build.sh").read_text(encoding="utf-8")

    def test_wkwebview_is_used_with_folder_scoped_read_access(self):
        for marker in ("#import <WebKit/WebKit.h>",
                       "@interface WQHTMLPreviewViewController : UIViewController <WKNavigationDelegate>",
                       "[WKWebView alloc] initWithFrame:CGRectZero configuration:configuration]",
                       "[fileURL URLByDeletingLastPathComponent]",
                       "[_webView loadFileURL:fileURL allowingReadAccessToURL:directoryURL];",
                       "configuration.websiteDataStore = [WKWebsiteDataStore nonPersistentDataStore];",
                       "allowsContentJavaScript = YES;",
                       "@selector(reload:)", "@selector(share:)"):
            self.assertIn(marker, self.main)
        self.assertIn("WQHTMLPreviewViewController", self.main)

    def test_html_is_routed_and_open_as_stays_available(self):
        for marker in ("WQOpenHTML", "wq_is_html_name(path)",
                       "[extension isEqualToString:@\"html\"]",
                       "[extension isEqualToString:@\"htm\"]",
                       "[extension isEqualToString:@\"xhtml\"]",
                       "if (mode == WQOpenAuto && wq_is_html_name(path)) mode = WQOpenHTML;",
                       "if (m == WQOpenHTML) {"):
            self.assertIn(marker, self.main)
        self.assertGreaterEqual(self.main.count("WQLocalizedNullable(@\"HTML Preview\")"), 2)
        # source text editing stays reachable from the folder context menu
        self.assertIn("wq_open_file(strongSelf.navigationController, latest.path, ro, WQOpenText)", self.main)

    def test_webkit_is_linked_in_app_and_host_checks(self):
        self.assertIn("-framework WebKit", self.build)
        for rel in ("tests/run_all_tests.sh", "tests/run_scan_ui_tests.sh"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("-framework WebKit", text, rel)
        # fork keepalive tests require the restored AVFoundation link too
        self.assertIn("-framework AVFoundation", (ROOT / "tests/run_scan_ui_tests.sh").read_text(encoding="utf-8"))

    def test_all_locales_have_html_preview_and_reload(self):
        tables = sorted(ROOT.glob("*.lproj/Localizable.strings"))
        self.assertEqual(len(tables), 44)
        for table in tables:
            text = table.read_text(encoding="utf-8")
            self.assertIn("\"HTML Preview\" = ", text, table.parent.name)
            self.assertIn("\"Reload\" = ", text, table.parent.name)
        zh = (ROOT / "zh-Hans.lproj/Localizable.strings").read_text(encoding="utf-8")
        self.assertIn("\"HTML Preview\" = \"HTML 预览\";", zh)
        self.assertIn("\"Reload\" = \"重新加载\";", zh)

    def test_preview_does_not_weaken_global_network_policy(self):
        self.assertNotIn("allowsArbitraryLoads", self.main)
        # The preview must not use a custom unreviewed URL scheme or load unsanitized HTML strings.
        self.assertNotIn("loadHTMLString:", self.main[self.main.index("@implementation WQHTMLPreviewViewController"):self.main.index("@end", self.main.index("@implementation WQHTMLPreviewViewController"))])

if __name__ == "__main__":
    unittest.main()
