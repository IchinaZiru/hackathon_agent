from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.models import GameState
from agent.context_builder import ContextBuilder
from agent.progress_controller import ProgressController


def make_game_state(
    *,
    time_elapsed_sec: int,
    time_remaining_sec: int,
    hint_history: list[dict] | None = None,
    phase: str = "playing",
) -> GameState:
    return GameState.from_dict(
        {
            "game_id": "game_001",
            "round_id": "round_001",
            "phase": phase,
            "time_elapsed_sec": time_elapsed_sec,
            "time_remaining_sec": time_remaining_sec,
            "wolf_player_id": "p3",
            "hint_history": hint_history or [],
            "wolf_state": {
                "zone": "river",
                "mouth_state": "open",
                "head_motion": "up",
                "is_visible": True,
            },
        }
    )


class ProgressControllerTest(unittest.TestCase):
    def setUp(self) -> None:
        self.context_builder = ContextBuilder()
        self.controller = ProgressController()

    def test_issue_first_hint_at_20_seconds(self) -> None:
        decision = self.controller.decide(
            self.context_builder.build(
                make_game_state(time_elapsed_sec=20, time_remaining_sec=40)
            )
        )
        self.assertEqual(decision.stage, "issue_hint_1")

    def test_issue_second_hint_at_40_seconds(self) -> None:
        decision = self.controller.decide(
            self.context_builder.build(
                make_game_state(
                    time_elapsed_sec=40,
                    time_remaining_sec=20,
                    hint_history=[{"hint_type": "zone", "hint_level": 1}],
                )
            )
        )
        self.assertEqual(decision.stage, "issue_hint_2")

    def test_issue_strong_hint_at_55_seconds(self) -> None:
        decision = self.controller.decide(
            self.context_builder.build(
                make_game_state(
                    time_elapsed_sec=55,
                    time_remaining_sec=5,
                    hint_history=[
                        {"hint_type": "zone", "hint_level": 1},
                        {"hint_type": "head", "hint_level": 2},
                    ],
                )
            )
        )
        self.assertEqual(decision.stage, "issue_strong_hint")

    def test_announce_end_after_time_limit(self) -> None:
        decision = self.controller.decide(
            self.context_builder.build(
                make_game_state(time_elapsed_sec=60, time_remaining_sec=0)
            )
        )
        self.assertEqual(decision.stage, "announce_end")


if __name__ == "__main__":
    unittest.main()
