"""Static guards for the two 0.9.78 correctness fixes from the upstream code audit."""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ReleaseFixesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = (ROOT / "main.m").read_text(encoding="utf-8")
        cls.access = (ROOT / "WQAccess.m").read_text(encoding="utf-8")
        cls.mtests = (ROOT / "tests/WQAccessMeasureTests.m").read_text(encoding="utf-8")
        cls.notes = (ROOT / "RELEASE_NOTES_0.9.78.md").read_text(encoding="utf-8")

    def test_update_cache_is_tied_to_this_source(self):
        for marker in ("WQUpdateAvailableSourcePref", "WQUpdateAvailableSource",
                       "kWQUpdateSourceURL = @\"https://raw.githubusercontent.com/CniMa404/WQFiles/main/source.json\"",
                       "BOOL sourceMatches = [knownSource isEqualToString:kWQUpdateSourceURL];",
                       "if (known.length && !sourceMatches) {",
                       "[defaults removeObjectForKey:kWQUpdateAvailablePref];",
                       "[defaults removeObjectForKey:kWQUpdateAvailableSourcePref];",
                       "last = nil;   // ask this source now instead of waiting out its interval",
                       "BOOL knownNewer = known.length && sourceMatches && WQVersionIsNewer(known, mine);",
                       "if (knownNewer) show(known);",
                       "else show(nil);   // also clears a banner whose version is no longer newer"):
            self.assertIn(marker, self.main, marker)

    def test_server_current_or_withdrawn_clears_cached_available(self):
        for marker in ("if (newer) {", "show(version);", "show(nil);",
                       "[defaults removeObjectForKey:kWQUpdateAvailablePref];",
                       "[defaults removeObjectForKey:kWQUpdateAvailableSourcePref];"):
            self.assertIn(marker, self.main, marker)
        # Both banner handlers need a nil/empty branch before formatting a title.
        self.assertGreaterEqual(self.main.count("- (void)showUpdateBanner:(NSString *)version"), 2)
        self.assertEqual(self.main.count("if (!version.length) {"), 2)
        self.assertIn("self.tableView.tableHeaderView = nil;", self.main)
        self.assertIn("_availableVersion = nil;", self.main)

    def test_bulk_measurement_requests_inode_and_link_attributes(self):
        for marker in ("ATTR_CMN_DEVID | ATTR_CMN_FILEID",
                       "ATTR_FILE_ALLOCSIZE | ATTR_FILE_LINKCOUNT",
                       "dev_t device = 0;", "uint64_t fileID = 0;",
                       "uint32_t linkCount = 0;", "off_t allocated = 0;",
                       "BOOL hasDevice = (returned.commonattr & ATTR_CMN_DEVID) != 0;",
                       "BOOL hasFileID = (returned.commonattr & ATTR_CMN_FILEID) != 0;",
                       "BOOL hasLinkCount = (returned.fileattr & ATTR_FILE_LINKCOUNT) != 0;",
                       "if (hasLinkCount) {", "if (sized) {"):
            self.assertIn(marker, self.access, marker)
        # Missing a field must take the fstat fallback rather than count garbage.
        self.assertIn("type == kWQObjectRegular && (!sized || !hasLinkCount || !hasFileID || !hasDevice)", self.access)
        self.assertIn("if (linkCount <= 1 || wq_measure_first_hard_link(bulkSeenLinks, device, fileID))", self.access)
        self.assertIn("NSMutableSet<NSString *> *bulkSeenLinks = bulk ? [seenLinks mutableCopy] : nil;", self.access)
        self.assertIn("if (bulkSeenLinks) [seenLinks unionSet:bulkSeenLinks];", self.access)
        self.assertIn("&bulkSkipped, noteLimit, bulkSeenLinks);", self.access)

    def test_stat_and_resumable_paths_dedupe_hardlinks(self):
        for marker in ("static BOOL wq_measure_first_hard_link(", "wq_measure_link_key(device, inode)",
                       "st.st_nlink > 1 && !wq_measure_first_hard_link(seenLinks, st.st_dev, (uint64_t)st.st_ino)",
                       "wq_measure_stat_entry(..., seenLinks)",
                       "wq_measure_directory(..., seenLinks)",
                       "NSMutableSet<NSString *> *seenLinks = [NSMutableSet new];",
                       "[saved[@\"links\"] isKindOfClass:NSArray.class]",
                       "@\"links\": seenLinks.allObjects"):
            # Use simpler substrings for the calls because their parameter names span lines.
            if marker.startswith("wq_measure_"):
                self.assertIn(marker.split("(")[0], self.access, marker)
            else:
                self.assertIn(marker, self.access, marker)
        self.assertGreaterEqual(self.access.count(", seenLinks);"), 3)
        self.assertEqual(self.access.count(", bulkSeenLinks);"), 1)
        self.assertIn("resumable walk counts a hard link once", self.mtests)
        self.assertIn("hard-link alias in many-file folder", self.mtests)
        self.assertIn("hard-linked file counted once", self.mtests)
        self.assertIn("hardStat.st_nlink == 2", self.mtests)

    def test_release_notes_state_limits_without_overclaiming(self):
        for marker in ("update-banner", "hard-linked inode once", "APFS clones",
                       "ten minutes", "0.9.78 / build 144"):
            self.assertIn(marker, self.notes, marker)


if __name__ == "__main__":
    unittest.main()
