from __future__ import annotations

from typing import Protocol

from .models import AgentContext, DisplayPolicyDecision, PlannedAction, SelectedHint


class MessageRenderer(Protocol):
    renderer_mode: str

    def render(
        self,
        context: AgentContext,
        action: PlannedAction,
        selected_hint: SelectedHint | None,
        policy: DisplayPolicyDecision,
    ) -> str: ...
