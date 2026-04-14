from __future__ import annotations

from typing import Any


class InputValidationError(ValueError):
    pass


class InputValidator:
    _REQUIRED_FIELDS = {
        "game_id",
        "round_id",
        "phase",
        "time_elapsed_sec",
        "time_remaining_sec",
        "wolf_player_id",
        "hint_history",
        "wolf_state",
    }
    _ALLOWED_PHASES = {"playing", "ended", "finished"}
    _REQUIRED_WOLF_STATE_FIELDS = {
        "zone",
        "mouth_state",
        "head_motion",
        "is_visible",
    }
    _ALLOWED_MOUTH_STATES = {"open", "closed"}
    _ALLOWED_HEAD_MOTIONS = {"up", "down", "left", "right"}

    def validate(self, payload: dict[str, Any]) -> None:
        self._validate_required_fields(payload)
        self._validate_phase(payload["phase"])
        self._validate_time(
            payload["time_elapsed_sec"],
            payload["time_remaining_sec"],
        )
        self._validate_hint_history(payload["hint_history"])
        self._validate_wolf_state(payload["wolf_state"])

    def _validate_required_fields(self, payload: dict[str, Any]) -> None:
        missing = sorted(self._REQUIRED_FIELDS - payload.keys())
        if missing:
            raise InputValidationError(
                f"Missing required field(s): {', '.join(missing)}"
            )

    def _validate_phase(self, phase: Any) -> None:
        if not isinstance(phase, str) or phase not in self._ALLOWED_PHASES:
            raise InputValidationError(f"Invalid phase: {phase!r}")

    def _validate_time(self, elapsed: Any, remaining: Any) -> None:
        if not isinstance(elapsed, int) or not isinstance(remaining, int):
            raise InputValidationError("time_elapsed_sec and time_remaining_sec must be integers")

        if elapsed < 0 or remaining < 0:
            raise InputValidationError("time values must be non-negative")

        if elapsed > 60 or remaining > 60:
            raise InputValidationError("time values must be within the 60 second game window")

        if elapsed + remaining != 60:
            raise InputValidationError("time_elapsed_sec + time_remaining_sec must equal 60")

    def _validate_hint_history(self, hint_history: Any) -> None:
        if not isinstance(hint_history, list):
            raise InputValidationError("hint_history must be a list")

    def _validate_wolf_state(self, wolf_state: Any) -> None:
        if not isinstance(wolf_state, dict):
            raise InputValidationError("wolf_state must be an object")

        missing = sorted(self._REQUIRED_WOLF_STATE_FIELDS - wolf_state.keys())
        if missing:
            raise InputValidationError(
                f"Missing wolf_state field(s): {', '.join(missing)}"
            )

        zone = wolf_state["zone"]
        mouth_state = wolf_state["mouth_state"]
        head_motion = wolf_state["head_motion"]
        is_visible = wolf_state["is_visible"]

        if not isinstance(zone, str) or not zone:
            raise InputValidationError("wolf_state.zone must be a non-empty string")

        if mouth_state not in self._ALLOWED_MOUTH_STATES:
            raise InputValidationError(f"Invalid wolf_state.mouth_state: {mouth_state!r}")

        if head_motion not in self._ALLOWED_HEAD_MOTIONS:
            raise InputValidationError(f"Invalid wolf_state.head_motion: {head_motion!r}")

        if not isinstance(is_visible, bool):
            raise InputValidationError("wolf_state.is_visible must be a boolean")
