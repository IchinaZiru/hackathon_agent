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
from agent.output_validator import OutputValidationError, OutputValidator


class FailingRenderer:
    renderer_mode = "llm"

    def render(self, context, action, selected_hint, policy):
        raise RuntimeError("renderer exploded")


class EmptyRenderer:
    renderer_mode = "llm"

    def render(self, context, action, selected_hint, policy):
        return ""


class InvalidTypeRenderer:
    renderer_mode = "llm"

    def render(self, context, action, selected_hint, policy):
        return 123


class LongTextRenderer:
    renderer_mode = "llm"

    def render(self, context, action, selected_hint, policy):
        return "あ" * 80


class OutputValidationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = json.loads(
            (ROOT / "stubs" / "scenario_hint_20.json").read_text(encoding="utf-8")
        )

    def test_output_validator_rejects_empty_text(self) -> None:
        validator = OutputValidator()

        with self.assertRaises(OutputValidationError):
            validator.validate_display_text("")

    def test_output_validator_rejects_invalid_type(self) -> None:
        validator = OutputValidator()

        with self.assertRaises(OutputValidationError):
            validator.validate_display_text(123)

    def test_output_validator_rejects_too_long_text(self) -> None:
        validator = OutputValidator(max_display_text_length=10)

        with self.assertRaises(OutputValidationError):
            validator.validate_display_text("長すぎる表示テキストです")

    def test_agent_falls_back_when_renderer_raises(self) -> None:
        agent = GameMasterAgent(renderer=FailingRenderer())

        result = agent.process(self.payload)

        self.assertEqual(result.audit_record["renderer"], "TemplateRenderer")
        self.assertTrue(result.audit_record["fallback"]["used"])
        self.assertTrue(result.audit_record["fallback_used"])
        self.assertEqual(
            result.audit_record["fallback"]["requested_renderer"],
            "FailingRenderer",
        )
        self.assertIn("renderer exploded", result.audit_record["fallback"]["reason"])
        self.assertIn("水辺エリア", result.response["display_text"])

    def test_agent_falls_back_when_renderer_returns_empty_text(self) -> None:
        agent = GameMasterAgent(renderer=EmptyRenderer())

        result = agent.process(self.payload)

        self.assertTrue(result.audit_record["fallback"]["used"])
        self.assertTrue(result.audit_record["fallback_used"])
        self.assertEqual(result.audit_record["renderer"], "TemplateRenderer")
        self.assertEqual(
            result.audit_record["fallback"]["reason"],
            "display_text must not be empty",
        )

    def test_agent_falls_back_when_renderer_returns_invalid_type(self) -> None:
        agent = GameMasterAgent(renderer=InvalidTypeRenderer())

        result = agent.process(self.payload)

        self.assertTrue(result.audit_record["fallback"]["used"])
        self.assertTrue(result.audit_record["fallback_used"])
        self.assertEqual(result.audit_record["renderer"], "TemplateRenderer")
        self.assertEqual(
            result.audit_record["fallback"]["reason"],
            "display_text must be a string",
        )

    def test_agent_falls_back_when_renderer_returns_too_long_text(self) -> None:
        agent = GameMasterAgent(
            renderer=LongTextRenderer(),
            output_validator=OutputValidator(max_display_text_length=40),
        )

        result = agent.process(self.payload)

        self.assertTrue(result.audit_record["fallback"]["used"])
        self.assertTrue(result.audit_record["fallback_used"])
        self.assertEqual(result.audit_record["renderer"], "TemplateRenderer")
        self.assertEqual(
            result.audit_record["fallback"]["reason"],
            "display_text must be at most 40 characters",
        )


if __name__ == "__main__":
    unittest.main()
