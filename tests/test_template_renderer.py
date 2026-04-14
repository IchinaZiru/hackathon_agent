from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.models import DisplayPolicyDecision, GameState, PlannedAction, SelectedHint
from agent.context_builder import ContextBuilder
from agent.template_renderer import TemplateRenderer


def make_game_state() -> GameState:
    return GameState.from_dict(
        {
            "game_id": "game_001",
            "round_id": "round_001",
            "phase": "playing",
            "time_elapsed_sec": 20,
            "time_remaining_sec": 40,
            "wolf_player_id": "p3",
            "hint_history": [],
            "wolf_state": {
                "zone": "river",
                "mouth_state": "open",
                "head_motion": "up",
                "is_visible": True,
            },
        }
    )


class TemplateRendererTest(unittest.TestCase):
    def setUp(self) -> None:
        self.context_builder = ContextBuilder()
        self.renderer = TemplateRenderer()
        self.context = self.context_builder.build(make_game_state())

    def test_renders_zone_hint_text(self) -> None:
        text = self.renderer.render(
            context=self.context,
            action=PlannedAction("issue_hint", 1, "zone_first", "normal", "test"),
            selected_hint=SelectedHint("zone", "river", 1, "hint.zone.river", 0.95),
            policy=DisplayPolicyDecision("hint", "normal_hint", 5, "normal"),
        )
        self.assertEqual(text, "ヒントです。人狼は今、水辺エリアにいます。")

    def test_renders_head_hint_text_naturally(self) -> None:
        text = self.renderer.render(
            context=self.context,
            action=PlannedAction("issue_hint", 2, "motion_focus", "normal", "test"),
            selected_hint=SelectedHint("head", "up", 2, "hint.head.up", 0.84),
            policy=DisplayPolicyDecision("hint", "normal_hint", 5, "normal"),
        )
        self.assertEqual(text, "ヒントです。人狼は今、上を向く動きが見えます。")

    def test_renders_strong_hint_text(self) -> None:
        text = self.renderer.render(
            context=self.context,
            action=PlannedAction(
                "issue_hint",
                3,
                "strongest_available",
                "high",
                "test",
            ),
            selected_hint=SelectedHint(
                "mouth",
                "closed",
                3,
                "strong.mouth.closed",
                0.86,
            ),
            policy=DisplayPolicyDecision("strong_hint", "highlight", 6, "high"),
        )
        self.assertEqual(
            text,
            "強ヒントです。人狼は今、口を閉じるしぐさがはっきり出ています。",
        )

    def test_strong_hint_uses_distinct_zone_expression(self) -> None:
        text = self.renderer.render(
            context=self.context,
            action=PlannedAction(
                "issue_hint",
                3,
                "strongest_available",
                "high",
                "test",
            ),
            selected_hint=SelectedHint("zone", "plaza", 3, "strong.zone.plaza", 0.55),
            policy=DisplayPolicyDecision("strong_hint", "highlight", 6, "high"),
        )
        self.assertEqual(text, "強ヒントです。人狼は今、広場エリアの近くです。")


if __name__ == "__main__":
    unittest.main()
