"""Manual CI stage only. Never invoked by discovery or by the offline run."""

import unittest
from roadmap.preaudit_spo.adapter import DocExtractor, Remote, sample, settings


class LiveContract(unittest.TestCase):
    def test_fixture_roundtrip(self):
        config = settings()
        self.assertEqual(config["PREAUDIT_LIVE"], "1", "Enable live test explicitly")
        client = DocExtractor(Remote(config))
        self.assertEqual(client.evaluate(sample("clean"))["status"], "SHADOW")
        self.assertEqual(client.evaluate(sample("dirty"))["status"], "ABSTAIN")
