from __future__ import annotations

from typing import Any


class OutputValidationError(ValueError):
    pass


class OutputValidator:
    def __init__(self, max_display_text_length: int = 120) -> None:
        self._max_display_text_length = max_display_text_length

    def validate_display_text(self, display_text: Any) -> None:
        if not isinstance(display_text, str):
            raise OutputValidationError("display_text must be a string")

        if not display_text.strip():
            raise OutputValidationError("display_text must not be empty")

        if len(display_text) > self._max_display_text_length:
            raise OutputValidationError(
                f"display_text must be at most {self._max_display_text_length} characters"
            )
