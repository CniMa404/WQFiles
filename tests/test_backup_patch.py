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

    def test_request_reload_is_coalesced(self):
        self.assertIn('_requestReloadScheduled', self.source)
        start = self.source.index('_server.requestHandler = ^(NSString *line)')
        block = self.source[start:self.source.index('    NSString *error = nil;', start)]
        self.assertIn('dispatch_after', block)
        self.assertIn('if (me->_requestReloadScheduled) return;', block)
        self.assertNotIn('[me.tableView reloadSections:', block)

    def test_version_is_bumped_for_backup_build(self):
        with (ROOT / 'Info.plist').open('rb') as plist_file:
            info = plistlib.load(plist_file)
        self.assertEqual(info['CFBundleShortVersionString'], '0.9.73')
        self.assertEqual(info['CFBundleVersion'], '139')
        self.assertTrue((ROOT / 'RELEASE_NOTES_0.9.73.md').exists())

    def test_persistent_diagnostics_are_present_and_routed(self):
        for marker in ('WQBackupDiagnostics.log', 'WQBackupSession.txt',
                       'previous session did not end cleanly',
                       'WQDiagHeartbeatTick', 'WQDiagStartSession', 'WQDiagStopSession',
                       'main heartbeat gap', 'slow request-list reload'):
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
