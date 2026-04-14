from __future__ import annotations

from .models import AgentContext, GameState


class ContextBuilder:
    def build(self, game_state: GameState) -> AgentContext:
        latest_hint = game_state.hint_history[-1] if game_state.hint_history else None
        issued_hint_levels = frozenset(item.hint_level for item in game_state.hint_history)
        issued_hint_types = frozenset(item.hint_type for item in game_state.hint_history)

        return AgentContext(
            game_state=game_state,
            issued_hint_levels=issued_hint_levels,
            issued_hint_types=issued_hint_types,
            latest_hint=latest_hint,
            total_hint_count=len(game_state.hint_history),
            is_endgame=game_state.time_elapsed_sec >= 55,
        )
