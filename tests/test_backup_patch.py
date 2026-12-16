import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class BackupPatchStaticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'WQWebServer.m').read_text(encoding='utf-8')

    def test_quiet_automation_header_is_honored(self):
        self.assertIn('x-wq-quiet', self.source)
        self.assertIn('if (![headers[@"x-wq-quiet"] isEqualToString:@"1"])', self.source)

    def test_paginated_listing_endpoint_is_routed(self):
        self.assertIn('@"/api/list/"', self.source)
        self.assertIn('@"total": @(total)', self.source)
        self.assertIn('if (limit > 5000) limit = 5000;', self.source)

    def test_request_reload_is_coalesced(self):
        self.assertIn('_requestReloadScheduled', self.source)
        start = self.source.index('_server.requestHandler = ^(NSString *line)')
        block = self.source[start:self.source.index('    NSString *error = nil;', start)]
        self.assertIn('dispatch_after', block)
        self.assertIn('if (me->_requestReloadScheduled) return;', block)
        self.assertNotIn('[me.tableView reloadSections:', block)

if __name__ == '__main__':
    unittest.main()
