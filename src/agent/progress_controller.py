from __future__ import annotations

from .models import AgentContext, ProgressDecision


class ProgressController:
    def decide(self, context: AgentContext) -> ProgressDecision:
        game_state = context.game_state

        if game_state.phase != "playing":
            if game_state.phase in {"ended", "finished"}:
                return ProgressDecision(stage="announce_end", reason="phase_not_playing")
            return ProgressDecision(stage="no_action", reason="unsupported_phase")

        if game_state.time_elapsed_sec >= 60 or game_state.time_remaining_sec <= 0:
            return ProgressDecision(stage="announce_end", reason="time_limit_reached")

        if game_state.time_elapsed_sec >= 55 and 3 not in context.issued_hint_levels:
            return ProgressDecision(stage="issue_strong_hint", reason="strong_hint_window")

        if game_state.time_elapsed_sec >= 40 and 2 not in context.issued_hint_levels:
            return ProgressDecision(stage="issue_hint_2", reason="second_hint_window")

        if game_state.time_elapsed_sec >= 20 and 1 not in context.issued_hint_levels:
            return ProgressDecision(stage="issue_hint_1", reason="first_hint_window")

        return ProgressDecision(stage="no_action", reason="outside_issue_window")
