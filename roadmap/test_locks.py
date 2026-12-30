import subprocess
import unittest
from unittest.mock import patch

from roadmap import ROOT, locks


class Locks(unittest.TestCase):
    def test_studies_and_dependencies(self):
        self.assertGreater(locks.verify(), 0)

    def test_reject_moved_tag(self):
        with (
            patch.object(locks, "git", return_value="0" * 40),
            self.assertRaises(ValueError),
        ):
            locks.verify()

    def test_ignore(self):
        for path in (
            ".env",
            "data/a.pdf",
            "private/account.json",
            "imports/data.parquet",
            "anonymous/ledger.csv",
            "reruns/test/a.html",
            "x.jsonl",
        ):
            self.assertEqual(
                subprocess.call(["git", "check-ignore", "-q", path], cwd=ROOT), 0
            )
