"""Small offline checks that need no downloaded data."""
import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import dataset


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.cache = Path(directory.name) / "issues.parquet"
        digest = hashlib.sha256(b"valid").hexdigest()
        self.enterContext(patch.object(dataset, "CACHE", self.cache))
        self.enterContext(patch.object(dataset, "DIGEST", digest))
        self.download = self.enterContext(patch.object(dataset, "urlopen"))

    def test_offline_reuse(self):
        self.cache.write_bytes(b"valid")
        dataset.ensure_snapshot()
        self.download.assert_not_called()

    def test_bad_download_preserves_existing_bytes(self):
        self.cache.write_bytes(b"old")
        self.download.return_value.__enter__.return_value.read.return_value = b"invalid"
        with self.assertRaises(ValueError):
            dataset.ensure_snapshot()
        self.assertEqual(self.cache.read_bytes(), b"old")

    def test_first_download(self):
        self.download.return_value.__enter__.return_value.read.return_value = b"valid"
        dataset.ensure_snapshot()
        self.assertEqual(self.cache.read_bytes(), b"valid")


class PreparationTests(unittest.TestCase):
    def test_only_eligible_unique_titles_reach_the_model(self):
        import pandas as pd

        bug = [{"name": "Bug"}]
        feature = [{"name": "Feature Request"}]
        frame = pd.DataFrame([
            ("[Bug] Same title", bug, None),
            ("Same TITLE!", feature, None),
            ("Mixed tags", feature + bug, None),
            ("Pull request", feature, {"url": "example"}),
            ("No label", [], None),
            (None, bug, None),
            ("[Bug]", bug, None),
            ("Real issue", feature, None),
        ], columns=["title", "labels", "pull_request"])
        self.assertEqual(dataset.prepare(frame).to_dict("records"),
                         [{"text": "real issue", "label": "feature"}])
