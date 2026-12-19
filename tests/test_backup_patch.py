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
        # Round 2: request traffic must not dispatch a main-queue block per
        # request, reload a table section, or rebuild a cell for every line.
        self.assertNotIn('dispatch_async(dispatch_get_main_queue(), ^{ log(line); })', self.source)
        self.assertEqual(self.source.count('if (log) log(line);'), 2)
        hstart = self.source.index('_server.requestHandler = ^(NSString *line)')
        handler = self.source[hstart:self.source.index('    NSString *error = nil;', hstart)]
        self.assertIn('[requestBuffer appendRequestLine:line generation:generation];', handler)
        # Capturing self on the connection thread would allow off-main VC dealloc.
        self.assertNotIn('weakSelf', handler)
        self.assertNotIn('typeof(self)', handler)
        buf = self.source[self.source.index('@implementation WQWebShareRequestBuffer'):]
        buf = buf[:buf.index('@end')]
        self.assertIn('@synchronized (self)', buf)
        self.assertIn('_pending.count > 8', buf)
        self.assertIn('1.0 * NSEC_PER_SEC', buf)
        self.assertIn('dispatch_after', buf)
        self.assertNotIn('dispatch_async(dispatch_get_main_queue()', buf)
        self.assertNotIn('reloadSections:', buf)
        self.assertIn('generation != _generation', buf)
        self.assertIn('flushBlock', buf)
        self.assertIn('gen != me->_requestGeneration', self.source)
        self.assertNotIn('_requestReloadScheduled', self.source)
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
        self.assertIn('shownCount >= kWQWebPageMaxEntries', self.source)
        self.assertIn('_listCacheSignature', self.source)
        self.assertIn('_listCacheNames', self.source)
        self.assertIn('WQWebDirectorySignature(&st)', self.source)
        self.assertIn('_listCacheLock', self.source)
        self.assertIn('WQWebListingGate', self.source)
        self.assertIn('WQWebBrowseGate', self.source)

    def test_round2_auth_header_zip_and_stop_gate_fixes(self):
        self.assertIn('BOOL authorized = [self authorized:headers[@"authorization"]];', self.source)
        self.assertIn('if (attempt && blockedFor > 0) {', self.source)
        self.assertIn('WQWebAuthLockout(++state.failures)', self.source)
        self.assertIn('_authStates[address] = state;', self.source)
        self.assertIn('[_authStates removeObjectForKey:address];', self.source)
        self.assertIn('NSMutableDictionary<NSString *, WQWebAuthState *> *_authStates', self.source)
        self.assertIn('end.location + end.length > kWQWebMaxHeader', self.source)
        # ZIP client-gone detection intentionally still treats EOF (recv==0) as gone
        # so a closed browser tab cancels a large archive build early.
        self.assertIn('return n == 0 || (n < 0', self.source)
        self.assertIn('NSString *downloadName', self.source)
        self.assertIn('[dir stringByAppendingPathComponent:@"archive.zip"]', self.source)
        self.assertIn('listsOwnTemp', self.source)
        self.assertIn('WQWebWaitGate', self.source)
        self.assertIn('@finally', self.source)
        self.assertIn('if (shownCount >= kWQWebPageMaxEntries)', self.source)
        self.assertIn('scaledValueForValue:44', self.source)
        self.assertIn('root hasSuffix:@"/"', self.source)

    def test_round2_broad_core_hazards(self):
        apps_support = (ROOT / 'WQAppsSupport.h').read_text(encoding='utf-8')
        self.assertIn('allSorted = [all sortedArrayUsingSelector:', apps_support)
        self.assertNotIn('for (NSString *other in all)', apps_support)
        archive = (ROOT / 'WQArchive.m').read_text(encoding='utf-8')
        self.assertIn('cdSize > 64ull * 1024 * 1024', archive)
        sharing = (ROOT / 'WQSharing.m').read_text(encoding='utf-8')
        self.assertIn('NSDate *launchTime = [NSDate date];', sharing)
        self.assertIn('[modified compare:launchTime]', sharing)

    def test_version_is_bumped_for_backup_build(self):
        with (ROOT / 'Info.plist').open('rb') as plist_file:
            info = plistlib.load(plist_file)
        self.assertEqual(info['CFBundleShortVersionString'], '0.9.78')
        self.assertEqual(info['CFBundleVersion'], '144')
        self.assertTrue((ROOT / 'RELEASE_NOTES_0.9.78.md').exists())
        self.assertTrue((ROOT / 'RELEASE_NOTES_0.9.76.md').exists())
        self.assertTrue((ROOT / 'RELEASE_NOTES_0.9.75.md').exists())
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
