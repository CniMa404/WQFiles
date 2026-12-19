"""Merge smoke guards for WQ Files 0.9.77: HTML Preview + upstream 0.9.74/0.9.75 main merged.

These are static host-side checks. They do not replace a device/UIKit run; they
do catch the specific merge regressions found in the third audit: lost upstream
feature code, lost fork links/hardening, stale install docs, and mixed line
endings. A release-IPA check runs when WQ_ARTIFACT_IPA points at the file.
"""
import hashlib
import json
import os
import plistlib
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_VERSION = '0.9.77'
EXPECTED_BUILD = '143'
EXPECTED_SIZE = 4250667
EXPECTED_SHA256 = 'e08376d915843c08d9544f1ac0412793e3655f0bae4dd07218ce304c710b8688'


class Round3MergeSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.info = plistlib.loads((ROOT / 'Info.plist').read_bytes())
        cls.source_json = json.loads((ROOT / 'source.json').read_text(encoding='utf-8'))
        cls.versions = cls.source_json['apps'][0]['versions']
        cls.main = (ROOT / 'main.m').read_text(encoding='utf-8')
        cls.webserver = (ROOT / 'WQWebServer.m').read_text(encoding='utf-8')
        cls.access = (ROOT / 'WQAccess.m').read_text(encoding='utf-8')

    def test_release_metadata_matches(self):
        self.assertEqual(self.info['CFBundleShortVersionString'], EXPECTED_VERSION)
        self.assertEqual(self.info['CFBundleVersion'], EXPECTED_BUILD)
        self.assertEqual(self.info.get('MinimumOSVersion'), '15.0')
        top = self.versions[0]
        self.assertEqual(top['version'], EXPECTED_VERSION)
        self.assertEqual(top['buildVersion'], EXPECTED_BUILD)
        self.assertEqual(top['size'], EXPECTED_SIZE)
        self.assertEqual(top['minOSVersion'], '15.0')
        self.assertEqual(top['downloadURL'],
            'https://github.com/CniMa404/WQFiles/releases/download/v%s/WQFiles.ipa' % EXPECTED_VERSION)
        self.assertEqual(len(self.versions), 46)
        keys = [(v.get('version'), v.get('buildVersion')) for v in self.versions]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertTrue((ROOT / ('RELEASE_NOTES_%s.md' % EXPECTED_VERSION)).is_file())

    def test_install_docs_use_current_release(self):
        backup = (ROOT / 'BACKUP_PATCH.md').read_text(encoding='utf-8')
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        changelog = (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8')
        self.assertIn('**WQ Files %s (%s)**' % (EXPECTED_VERSION, EXPECTED_BUILD), backup)
        self.assertIn('releases/download/v%s/WQFiles.ipa' % EXPECTED_VERSION, backup)
        self.assertIn('**Backup fork (%s, build %s):**' % (EXPECTED_VERSION, EXPECTED_BUILD), readme)
        self.assertNotIn('current 0.9.75 build', readme)
        self.assertNotIn('for 0.9.75 release', readme)
        self.assertIn('## %s — %s' % (EXPECTED_VERSION, EXPECTED_BUILD), changelog)
        self.assertIn(EXPECTED_SHA256, changelog)
        self.assertIn(f'{EXPECTED_SIZE:,}', changelog)
        # The 0.9.77 docs were checked for accidental CRLF mixing.
        for name in ('CHANGELOG.md', 'BACKUP_PATCH.md', 'README.md', 'source.json'):
            self.assertNotIn(b'\r\n', (ROOT / name).read_bytes(), name)

    def test_upstream_0973_feature_code_is_present(self):
        for marker in ('WQGridTile', 'WQGridRowCell', 'gridColumnsForWidth:', 'gridTileTapped:',
                       'gridTileMenu:', 'activateItemAtIndex:', 'wq_thumbnail_kind',
                       'wq_thumbnail_make', 'wq_thumbnail_cached', 'wq_thumbnail_request',
                       'thumbnailArrivedFor:', 'wq_kind_text', 'offersSelection',
                       'enterSelection', 'selectAll', 'moveSelected', 'deleteSelected',
                       'wq_outermost_items', 'dropVanishedMatches', 'wq_open_file',
                       'offerHotdogSetupIfNeeded', 'wq_system_areas_offered',
                       'wq_write_refusal'):
            self.assertIn(marker, self.main, marker)
        self.assertIn('wq_write_refusal', self.access)
        self.assertIn('wq_system_areas_offered', self.access)
        media = (ROOT / 'WQMediaStream.m').read_text(encoding='utf-8')
        self.assertIn('assetForName:(NSString *)name size:(unsigned long long)size read:', media)
        self.assertIn('Icons view', (ROOT / 'RELEASE_NOTES_0.9.73.md').read_text(encoding='utf-8'))
        self.assertIn('File kinds', (ROOT / 'RELEASE_NOTES_0.9.76.md').read_text(encoding='utf-8'))

    def test_fork_hardening_and_fork_owned_links_survive(self):
        for marker in ('backup-0.9.77', 'WQWebShareRequestBuffer', 'WQWebAuthState',
                       'WQWebWaitGate', 'WQDiagStartSession', '/api/list/', '/api/health',
                       'WQKeepAliveStart'):
            self.assertIn(marker, self.webserver, marker)
        self.assertIn('https://raw.githubusercontent.com/CniMa404/WQFiles/main/source.json', self.main)
        self.assertNotIn('raw.githubusercontent.com/kolbicz/WQFiles/main/source.json', self.main)
        self.assertIn('https://github.com/CniMa404/WQFiles/releases/latest', self.main)
        self.assertIn('UIBackgroundModes', (ROOT / 'Info.plist').read_text(encoding='utf-8'))
        self.assertIn('NSLocalNetworkUsageDescription', (ROOT / 'Info.plist').read_text(encoding='utf-8'))
        workflow = (ROOT / '.github/workflows/build-backup-patch.yml').read_text(encoding='utf-8')
        self.assertIn("grep -q '0.9.77' Info.plist", workflow)
        for marker in ('WQWebShareRequestBuffer', 'WQWebAuthState', 'WQWebWaitGate'):
            self.assertIn('grep -q ' + "'" + marker + "'", workflow)

    def test_optional_release_ipa_if_supplied(self):
        ipa_path = os.environ.get('WQ_ARTIFACT_IPA')
        if not ipa_path:
            self.skipTest('set WQ_ARTIFACT_IPA to check a downloaded release IPA')
        data = Path(ipa_path).read_bytes()
        self.assertEqual(len(data), EXPECTED_SIZE)
        self.assertEqual(hashlib.sha256(data).hexdigest(), EXPECTED_SHA256)
        with zipfile.ZipFile(ipa_path) as archive:
            self.assertIsNone(archive.testzip())
            info = plistlib.loads(archive.read('Payload/WQFiles.app/Info.plist'))
            self.assertEqual(info['CFBundleShortVersionString'], EXPECTED_VERSION)
            self.assertEqual(info['CFBundleVersion'], EXPECTED_BUILD)
            self.assertEqual(info.get('WQBuildCommit'), 'be4523d')
            self.assertEqual(info.get('UIBackgroundModes'), ['audio'])
            names = archive.namelist()
            languages = {n.split('/')[2] for n in names if n.startswith('Payload/WQFiles.app/') and len(n.split('/')) > 2 and n.split('/')[2].endswith('.lproj')}
            self.assertEqual(len(languages), 44)
            notes_path = 'Payload/WQFiles.app/ReleaseNotes/RELEASE_NOTES_%s.md' % EXPECTED_VERSION
            self.assertEqual(archive.read(notes_path), (ROOT / ('RELEASE_NOTES_%s.md' % EXPECTED_VERSION)).read_bytes())
            self.assertIn('Payload/WQFiles.app/ReleaseNotes/RELEASE_NOTES_0.9.73.md', names)
            executable = archive.read('Payload/WQFiles.app/WQFiles')
            self.assertIn(b'backup-0.9.77', executable)
            self.assertNotIn(b'backup-0.9.76', executable)


if __name__ == '__main__':
    unittest.main()
