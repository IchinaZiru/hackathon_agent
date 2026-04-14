from __future__ import annotations

from typing import Any

from .models import AgentContext, DisplayPolicyDecision, PlannedAction, SelectedHint


class ResponseBuilder:
    def build(
        self,
        context: AgentContext,
        action: PlannedAction,
        selected_hint: SelectedHint | None,
        policy: DisplayPolicyDecision,
        display_text: str,
    ) -> dict[str, Any]:
        game_state = context.game_state
        hint_payload = selected_hint.to_dict() if selected_hint else None
        reason = action.reason
        if selected_hint:
            reason = f"{selected_hint.source_type}_hint_level_{selected_hint.hint_level}"

        return {
            "game_id": game_state.game_id,
            "round_id": game_state.round_id,
            "action_type": action.action_type,
            "message_type": policy.message_type,
            "display_text": display_text,
            "display_style": policy.display_style,
            "display_duration_sec": policy.display_duration_sec,
            "priority": policy.priority,
            "reason": reason,
            "hint": hint_payload,
        }
