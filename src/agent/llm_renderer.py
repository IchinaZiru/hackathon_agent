from __future__ import annotations

from .config import AgentConfig
from .models import AgentContext, DisplayPolicyDecision, PlannedAction, SelectedHint


class LLMRenderer:
    renderer_mode = "llm"

    def __init__(self, config: AgentConfig) -> None:
        self._config = config

    @classmethod
    def is_available(cls) -> bool:
        return False

    def render(
        self,
        context: AgentContext,
        action: PlannedAction,
        selected_hint: SelectedHint | None,
        policy: DisplayPolicyDecision,
    ) -> str:
        raise NotImplementedError(
            "LLMRenderer is reserved for a future implementation."
        )
