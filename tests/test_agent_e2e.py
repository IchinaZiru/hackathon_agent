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


class AgentE2ETest(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = GameMasterAgent()
        self.stub_dir = ROOT / "stubs"

    def _run_stub(self, file_name: str):
        payload = json.loads((self.stub_dir / file_name).read_text(encoding="utf-8"))
        return self.agent.process(payload)

    def test_hint_20_stub(self) -> None:
        result = self._run_stub("scenario_hint_20.json")

        self.assertEqual(result.response["action_type"], "issue_hint")
        self.assertEqual(result.response["message_type"], "hint")
        self.assertEqual(result.response["hint"]["source_type"], "zone")
        self.assertIn("水辺エリア", result.response["display_text"])
        self.assertEqual(result.audit_record["renderer"], "TemplateRenderer")
        self.assertEqual(result.audit_record["selected_hint_source"], "zone")
        self.assertEqual(result.audit_record["renderer_mode"], "template")
        self.assertEqual(result.audit_record["template_version"], "v1")
        self.assertFalse(result.audit_record["fallback"]["used"])
        self.assertFalse(result.audit_record["fallback_used"])
        self.assertEqual(result.audit_record["context"]["total_hint_count"], 0)

    def test_hint_40_stub(self) -> None:
        result = self._run_stub("scenario_hint_40.json")

        self.assertEqual(result.response["action_type"], "issue_hint")
        self.assertEqual(result.response["message_type"], "hint")
        self.assertIn(result.response["hint"]["source_type"], {"head", "mouth"})
        self.assertNotEqual(result.response["hint"]["source_type"], "zone")
        self.assertEqual(result.response["hint"]["hint_level"], 2)
        self.assertIn(
            result.response["display_text"],
            {
                "ヒントです。人狼は今、上を向く動きが見えます。",
                "ヒントです。人狼は今、口を開くしぐさが見えます。",
            },
        )

    def test_strong_55_stub(self) -> None:
        result = self._run_stub("scenario_strong_55.json")

        self.assertEqual(result.response["action_type"], "issue_hint")
        self.assertEqual(result.response["message_type"], "strong_hint")
        self.assertEqual(result.response["display_style"], "highlight")
        self.assertEqual(result.response["hint"]["source_type"], "mouth")
        self.assertIn("強ヒントです。", result.response["display_text"])
        self.assertIn("口を閉じるしぐさ", result.response["display_text"])
        self.assertEqual(len(result.audit_record["candidates"]), 3)
        self.assertFalse(result.audit_record["fallback"]["used"])
        self.assertFalse(result.audit_record["fallback_used"])
        self.assertTrue(result.audit_record["context"]["is_endgame"])



if __name__ == "__main__":
    unittest.main()
