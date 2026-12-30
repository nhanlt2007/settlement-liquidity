from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import demo
from roadmap.preaudit_spo.ticket import verify_ticket


class Export(unittest.TestCase):
    def test_cli_json_html_and_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            stream = StringIO()
            with (
                patch.object(demo, "output", return_value=folder),
                redirect_stdout(stream),
            ):
                t = demo.run()
            cli = stream.getvalue().rstrip()
            verify_ticket(folder, cli, t["head"])
            self.assertEqual([x["status"] for x in t["events"]], ["ABSTAIN", "SHADOW"])
            self.assertIn("35 triệu", cli)
            for ext in ("md", "html", "json"):
                p = folder / ("ticket." + ext)
                s = p.read_text()
                p.write_text(s.replace("ABSTAIN", "APPROVE"))
                with self.assertRaises(ValueError):
                    verify_ticket(folder, cli, t["head"])
                p.write_text(s)
            with self.assertRaises(ValueError):
                verify_ticket(folder, cli, "0" * 64)
            self.assertEqual(json.loads((folder / "ticket.json").read_text()), t)


class Publication(unittest.TestCase):
    def test_publication_matches_artifacts(self):
        from .publication import HERE, exhibits
        import xml.etree.ElementTree as ET

        data = json.loads((HERE / "synthetic_summary.json").read_text())
        self.assertEqual(len(data["stress"]), 8)
        for name, body in exhibits(data).items():
            self.assertEqual(body, (HERE / name).read_text())
            if name.endswith(".svg"):
                self.assertEqual(ET.fromstring(body).get("role"), "img")

    def test_separate_safety_and_joint_gate(self):
        from .publication import HERE

        data = json.loads((HERE / "synthetic_summary.json").read_text())
        rows = {r["method"]: r for r in data["comparison"]["pooled"]}
        lean = rows["V24_LEAN"]
        self.assertEqual(
            (lean["failed"], lean["windows"], lean["safety"], lean["passed"]),
            (0, 675200, 8, 1),
        )
        self.assertGreater(rows["V25"]["cost"], lean["cost"])
        self.assertFalse(rows["V25"]["frontier"])
        self.assertTrue(lean["frontier"])
