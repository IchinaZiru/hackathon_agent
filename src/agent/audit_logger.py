from __future__ import annotations

from typing import Any

from .config import AgentConfig
from .models import (
    AgentContext,
    DisplayPolicyDecision,
    HintCandidate,
    PlannedAction,
    ProgressDecision,
    RenderResult,
    SelectedHint,
)


class AuditLogger:
    def build_record(
        self,
        context: AgentContext,
        config: AgentConfig,
        progress: ProgressDecision,
        action: PlannedAction,
        candidates: list[HintCandidate],
        selected_hint: SelectedHint | None,
        policy: DisplayPolicyDecision,
        response: dict[str, Any],
        render_result: RenderResult,
    ) -> dict[str, Any]:
        game_state = context.game_state
        return {
            "game_id": game_state.game_id,
            "round_id": game_state.round_id,
            "phase": game_state.phase,
            "time_elapsed_sec": game_state.time_elapsed_sec,
            "selected_hint_source": selected_hint.source_type if selected_hint else None,
            "renderer_mode": config.renderer_mode,
            "template_version": config.template_version,
            "fallback_used": render_result.fallback_used,
            "context": context.to_dict(),
            "config": config.to_dict(),
            "progress": progress.to_dict(),
            "action": action.to_dict(),
            "candidates": [candidate.to_dict() for candidate in candidates],
            "selected_hint": selected_hint.to_dict() if selected_hint else None,
            "display_policy": policy.to_dict(),
            "renderer": render_result.renderer_name,
            "fallback": {
                "used": render_result.fallback_used,
                "reason": render_result.fallback_reason,
                "requested_renderer": render_result.requested_renderer_name,
                "final_renderer": render_result.renderer_name,
            },
            "response": response,
        }
