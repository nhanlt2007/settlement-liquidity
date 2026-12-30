"""Injected transport tests are offline. Live contract requires explicit opt-in."""

import json
import unittest
from unittest.mock import Mock, patch

from roadmap.preaudit_spo.adapter import DocExtractor, Remote, sample

CONFIG = dict(PREAUDIT_URL="https://demo.invalid/extract", PREAUDIT_TOKEN="fixture")


@patch("roadmap.preaudit_spo.adapter.time.sleep")
class Contract(unittest.TestCase):
    def run_client(self, events, config=CONFIG):
        send = Mock(side_effect=events)
        risk = Mock(return_value=dict(requested=1, reserve=1, probability=0.02))
        out = DocExtractor(Remote(config, send)).evaluate(sample("clean"), risk)
        if out["status"] == "ABSTAIN":
            risk.assert_not_called()
        for call in send.call_args_list:
            self.assertEqual(call.args[3], 3)
        self.assertFalse(out["execution"])
        return out, send.call_count

    def test_retry_then_success(self, _):
        out, n = self.run_client(
            [TimeoutError(), (503, b""), (200, json.dumps(sample("clean")).encode())]
        )
        self.assertEqual((out["status"], n), ("SHADOW", 3))

    def test_timeout_and_retry_budget(self, _):
        for error in (TimeoutError(), (429, b""), ConnectionResetError()):
            out, n = self.run_client([error] * 3)
            self.assertEqual((out["status"], n), ("ABSTAIN", 3))

    def test_schema_redirect_and_source(self, _):
        altered = sample("clean")
        altered["outlays"][0]["vnd"] += 1
        for response in (
            (302, b""),
            (401, b""),
            (200, b"null"),
            (200, b"oops"),
            (200, b'{"fee":1,"fee":2}'),
            (200, b"{}"),
            (200, json.dumps(altered).encode()),
        ):
            out, n = self.run_client([response])
            self.assertEqual((out["status"], n), ("ABSTAIN", 1))

    def test_no_invalid_destination_or_private_payload(self, _):
        for url in (
            "http://demo.invalid",
            "https://@demo.invalid",
            "https://demo.invalid/?p=1",
            "",
        ):
            out, n = self.run_client([], dict(CONFIG, PREAUDIT_URL=url))
            self.assertEqual((out["status"], n), ("ABSTAIN", 0))
        transport = Mock()
        with self.assertRaises(ValueError):
            Remote(CONFIG, transport).extract({"extra": True})
        transport.assert_not_called()
