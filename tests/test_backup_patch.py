import pathlib
import plistlib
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

    def test_request_history_updates_in_place_with_coalescing(self):
        # H3/H4 regression: request traffic must not dispatch a main-queue block
        # per request, reload a table section, or rebuild a cell for every line.
        self.assertNotIn('dispatch_async(dispatch_get_main_queue(), ^{ log(line); })', self.source)
        self.assertEqual(self.source.count('if (log) log(line);'), 2)
        start = self.source.index('- (void)appendRequestLine:')
        block = self.source[start:self.source.index('- (void)applyRequestLines:', start)]
        self.assertIn('@synchronized (self)', block)
        self.assertIn('_requestReloadScheduled', block)
        self.assertIn('_pendingRequests.count > 8', block)
        self.assertIn('dispatch_after', block)
        self.assertNotIn('dispatch_async(dispatch_get_main_queue()', block)
        self.assertNotIn('reloadSections:', block)
        self.assertIn('generation != me->_requestGeneration', block)
        apply_block = self.source[self.source.index('- (void)applyRequestLines:'):self.source.index('- (void)configureRequestCell:', self.source.index('- (void)applyRequestLines:'))]
        self.assertIn('indexPathsForVisibleRows', apply_block)
        self.assertIn('[merged addObjectsFromArray:_requests]', apply_block)
        self.assertIn('insertRowsAtIndexPaths', apply_block)
        self.assertNotIn('reloadSections:', apply_block)
        self.assertNotIn('reloadData', apply_block)
        self.assertNotIn('reloadSections:[NSIndexSet indexSetWithIndex:3]', self.source)

    def test_share_table_cells_are_reused_and_footer_is_cached(self):
        self.assertNotIn('reuseIdentifier:nil', self.source)
        for identifier in ('WQShareStatusCell', 'WQShareDetailCell', 'WQShareUploadCell',
                           'WQShareReplaceCell', 'WQShareActionCell', 'WQShareRequestCell'):
            self.assertIn('dequeueReusableCellWithIdentifier:@"' + identifier + '"', self.source)
        self.assertIn('_footerText', self.source)
        self.assertIn('_footerGeneration', self.source)
        self.assertIn('WQWebQRCodeContext()', self.source)
        self.assertIn('heightForRowAtIndexPath', self.source)
        self.assertIn('line.length > 512', self.source)

    def test_large_browse_pages_are_bounded_and_list_pages_reuse_a_snapshot(self):
        self.assertIn('kWQWebPageMaxEntries = 5000', self.source)
        self.assertIn('names.count > kWQWebPageMaxEntries', self.source)
        self.assertIn('_listCacheSignature', self.source)
        self.assertIn('_listCacheNames', self.source)
        self.assertIn('WQWebDirectorySignature(&st)', self.source)
        self.assertIn('_listCacheLock', self.source)
        self.assertIn('WQWebListingGate', self.source)
        self.assertIn('WQWebBrowseGate', self.source)

    def test_version_is_bumped_for_backup_build(self):
        with (ROOT / 'Info.plist').open('rb') as plist_file:
            info = plistlib.load(plist_file)
        self.assertEqual(info['CFBundleShortVersionString'], '0.9.74')
        self.assertEqual(info['CFBundleVersion'], '140')
        self.assertTrue((ROOT / 'RELEASE_NOTES_0.9.74.md').exists())
        self.assertTrue((ROOT / 'RELEASE_NOTES_0.9.73.md').exists())

    def test_persistent_diagnostics_are_present_and_routed(self):
        for marker in ('WQBackupDiagnostics.log', 'WQBackupSession.txt',
                       'previous session did not end cleanly',
                       'WQDiagHeartbeatTick', 'WQDiagStartSession', 'WQDiagStopSession',
                       'main heartbeat gap', 'slow request-list update'):
            self.assertIn(marker, self.source)
        self.assertIn('@"/api/diagnostics"', self.source)
        self.assertIn('@"/api/health"', self.source)
        self.assertIn('WQDiagLog(@"session start', self.source)
        self.assertIn('WQDiagWriteState', self.source)

    def test_background_audio_keepalive_is_wired(self):
        with (ROOT / 'Info.plist').open('rb') as plist_file:
            info = plistlib.load(plist_file)
        self.assertEqual(info.get('UIBackgroundModes'), ['audio'])
        self.assertIn('AVAudioSessionCategoryPlayback', self.source)
        self.assertIn('WQKeepAliveStart();', self.source)
        self.assertIn('WQKeepAliveStop();', self.source)
        self.assertNotIn('UIApplicationDidEnterBackgroundNotification', self.source)
        build = (ROOT / 'build.sh').read_text(encoding='utf-8')
        self.assertIn('-framework AVFoundation', build)
        regressions = (ROOT / 'tests' / 'run_all_tests.sh').read_text(encoding='utf-8')
        self.assertGreaterEqual(regressions.count('-framework AVFoundation'), 3)
        scan_ui = (ROOT / 'tests' / 'run_scan_ui_tests.sh').read_text(encoding='utf-8')
        self.assertIn('-framework AVFoundation', scan_ui)

    def test_footer_translations_are_updated_not_overwritten_in_english(self):
        key_prefix = '"Open the address in a browser on a computer or phone on the same Wi-Fi'
        import json
        english = None
        tables = sorted(ROOT.glob('*.lproj/Localizable.strings'))
        self.assertGreaterEqual(len(tables), 44)
        for table in tables:
            line = next((l for l in table.read_text(encoding='utf-8').splitlines()
                         if l.startswith(key_prefix)), None)
            self.assertIsNotNone(line, table.parent.name)
            value = json.loads(line[line.index(' = ') + 3:].rstrip(';'))
            if table.parent.name == 'en.lproj':
                english = value
                self.assertNotIn('leave WQ Files', value)
                self.assertIn('experimental', value.lower())
            else:
                self.assertNotEqual(value.strip(), (english or '').strip(), table.parent.name)
                self.assertGreater(len(value.strip()), 40, table.parent.name)
        self.assertIsNotNone(english)

if __name__ == '__main__':
    unittest.main()
