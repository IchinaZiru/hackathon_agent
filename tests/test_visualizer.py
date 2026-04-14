from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.agent import GameMasterAgent
from agent.visualizer import build_html_report


class VisualizerTest(unittest.TestCase):
    def test_build_html_report_contains_key_sections(self) -> None:
        payload = json.loads(
            (ROOT / "stubs" / "scenario_hint_20.json").read_text(encoding="utf-8")
        )
        result = GameMasterAgent().process(payload)
        report = build_html_report(
            [
                {
                    "stub_path": "stubs/scenario_hint_20.json",
                    "response": result.response,
                    "audit_record": result.audit_record,
                }
            ]
        )

        self.assertIn("Agent Stub Visualizer", report)
        self.assertIn("Display Text", report)
        self.assertIn("Candidates", report)
        self.assertIn("水辺エリア", report)
        self.assertIn("TemplateRenderer", report)


if __name__ == "__main__":
    unittest.main()
