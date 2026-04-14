from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.hint_selector import HintSelector
from agent.context_builder import ContextBuilder
from agent.models import GameState, HintCandidate, PlannedAction


def make_game_state(hint_history: list[dict]) -> GameState:
    return GameState.from_dict(
        {
            "game_id": "game_001",
            "round_id": "round_001",
            "phase": "playing",
            "time_elapsed_sec": 40,
            "time_remaining_sec": 20,
            "wolf_player_id": "p3",
            "hint_history": hint_history,
            "wolf_state": {
                "zone": "river",
                "mouth_state": "open",
                "head_motion": "up",
                "is_visible": True,
            },
        }
    )


class HintSelectorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.context_builder = ContextBuilder()
        self.selector = HintSelector()

    def test_second_hint_avoids_repeating_zone(self) -> None:
        selected = self.selector.select(
            context=self.context_builder.build(
                make_game_state([{"hint_type": "zone", "hint_level": 1}])
            ),
            candidates=[
                HintCandidate("zone", "river", 0.42, 2),
                HintCandidate("head", "up", 0.84, 2),
                HintCandidate("mouth", "open", 0.80, 2),
            ],
            action=PlannedAction(
                action_type="issue_hint",
                hint_level=2,
                hint_mode="motion_focus",
                priority="normal",
                reason="test",
            ),
        )

        self.assertIsNotNone(selected)
        self.assertEqual(selected.source_type, "head")
        self.assertEqual(selected.template_key, "hint.head.up")

    def test_strong_hint_prefers_unused_candidate(self) -> None:
        selected = self.selector.select(
            context=self.context_builder.build(
                make_game_state(
                    [
                        {"hint_type": "zone", "hint_level": 1},
                        {"hint_type": "head", "hint_level": 2},
                    ]
                )
            ),
            candidates=[
                HintCandidate("zone", "plaza", 0.55, 3),
                HintCandidate("head", "left", 0.90, 3),
                HintCandidate("mouth", "closed", 0.86, 3),
            ],
            action=PlannedAction(
                action_type="issue_hint",
                hint_level=3,
                hint_mode="strongest_available",
                priority="high",
                reason="test",
            ),
        )

        self.assertIsNotNone(selected)
        self.assertEqual(selected.source_type, "mouth")
        self.assertEqual(selected.template_key, "strong.mouth.closed")


if __name__ == "__main__":
    unittest.main()
