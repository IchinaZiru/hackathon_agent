from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from agent.context_builder import ContextBuilder
from agent.input_validator import InputValidationError, InputValidator
from agent.models import GameState


def make_payload() -> dict:
    return {
        "game_id": "game_001",
        "round_id": "round_001",
        "phase": "playing",
        "time_elapsed_sec": 20,
        "time_remaining_sec": 40,
        "wolf_player_id": "p3",
        "hint_history": [
            {"hint_type": "zone", "hint_level": 1},
        ],
        "wolf_state": {
            "zone": "river",
            "mouth_state": "open",
            "head_motion": "up",
            "is_visible": True,
        },
    }


class InputLayersTest(unittest.TestCase):
    def setUp(self) -> None:
        self.validator = InputValidator()
        self.context_builder = ContextBuilder()

    def test_validator_accepts_valid_payload(self) -> None:
        self.validator.validate(make_payload())

    def test_validator_rejects_invalid_phase(self) -> None:
        payload = copy.deepcopy(make_payload())
        payload["phase"] = "paused"

        with self.assertRaises(InputValidationError):
            self.validator.validate(payload)

    def test_validator_rejects_invalid_time(self) -> None:
        payload = copy.deepcopy(make_payload())
        payload["time_remaining_sec"] = 41

        with self.assertRaises(InputValidationError):
            self.validator.validate(payload)

    def test_validator_rejects_invalid_wolf_state(self) -> None:
        payload = copy.deepcopy(make_payload())
        payload["wolf_state"]["mouth_state"] = "smile"

        with self.assertRaises(InputValidationError):
            self.validator.validate(payload)

    def test_context_builder_creates_derived_values(self) -> None:
        game_state = GameState.from_dict(make_payload())
        context = self.context_builder.build(game_state)

        self.assertEqual(context.game_state.game_id, "game_001")
        self.assertEqual(context.issued_hint_levels, frozenset({1}))
        self.assertEqual(context.issued_hint_types, frozenset({"zone"}))
        self.assertEqual(context.total_hint_count, 1)
        self.assertFalse(context.is_endgame)
        self.assertIsNotNone(context.latest_hint)
        self.assertEqual(context.latest_hint.hint_type, "zone")


if __name__ == "__main__":
    unittest.main()
