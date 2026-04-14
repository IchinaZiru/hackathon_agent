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
from agent.config import AgentConfig, load_agent_config
from agent.renderer_factory import RendererFactory
from agent.template_renderer import TemplateRenderer


class ConfigManagementTest(unittest.TestCase):
    def setUp(self) -> None:
        self.factory = RendererFactory()
        self.stub_payload = json.loads(
            (ROOT / "stubs" / "scenario_hint_20.json").read_text(encoding="utf-8")
        )

    def test_load_agent_config_defaults(self) -> None:
        config = load_agent_config()

        self.assertEqual(config.renderer_mode, "template")
        self.assertEqual(config.template_version, "v1")
        self.assertFalse(config.llm_enabled)
        self.assertEqual(config.model_version, "unconfigured")
        self.assertEqual(config.prompt_version, "v1")
        self.assertEqual(config.fallback_mode, "template")

    def test_load_agent_config_applies_overrides(self) -> None:
        config = load_agent_config(
            {
                "renderer_mode": "llm",
                "template_version": "v2",
                "llm_enabled": True,
                "model_version": "gpt-future",
                "prompt_version": "prompt-v3",
                "fallback_mode": "error",
            }
        )

        self.assertEqual(config.renderer_mode, "llm")
        self.assertEqual(config.template_version, "v2")
        self.assertTrue(config.llm_enabled)
        self.assertEqual(config.model_version, "gpt-future")
        self.assertEqual(config.prompt_version, "prompt-v3")
        self.assertEqual(config.fallback_mode, "error")

    def test_renderer_factory_uses_template_by_default(self) -> None:
        renderer = self.factory.create(AgentConfig())

        self.assertIsInstance(renderer, TemplateRenderer)
        self.assertEqual(renderer.renderer_mode, "template")
        self.assertEqual(renderer.template_version, "v1")

    def test_renderer_factory_falls_back_when_llm_is_unavailable(self) -> None:
        renderer = self.factory.create(
            AgentConfig(
                renderer_mode="llm",
                llm_enabled=True,
                fallback_mode="template",
                template_version="v2",
            )
        )

        self.assertIsInstance(renderer, TemplateRenderer)
        self.assertEqual(renderer.template_version, "v2")

    def test_renderer_factory_raises_when_llm_unavailable_and_fallback_disabled(self) -> None:
        with self.assertRaises(RuntimeError):
            self.factory.create(
                AgentConfig(
                    renderer_mode="llm",
                    llm_enabled=True,
                    fallback_mode="error",
                )
            )

    def test_game_master_agent_accepts_config_injection(self) -> None:
        agent = GameMasterAgent(
            config=AgentConfig(
                renderer_mode="llm",
                llm_enabled=True,
                model_version="gpt-future",
                prompt_version="prompt-v9",
                fallback_mode="template",
                template_version="v2",
            )
        )

        result = agent.process(self.stub_payload)

        self.assertEqual(result.audit_record["config"]["renderer_mode"], "llm")
        self.assertEqual(result.audit_record["config"]["template_version"], "v2")
        self.assertEqual(result.audit_record["config"]["model_version"], "gpt-future")
        self.assertEqual(result.audit_record["config"]["prompt_version"], "prompt-v9")
        self.assertEqual(result.audit_record["renderer"], "TemplateRenderer")
        self.assertEqual(result.audit_record["renderer_mode"], "llm")
        self.assertEqual(result.audit_record["template_version"], "v2")
        self.assertFalse(result.audit_record["fallback_used"])
        self.assertIn("水辺エリア", result.response["display_text"])


if __name__ == "__main__":
    unittest.main()
