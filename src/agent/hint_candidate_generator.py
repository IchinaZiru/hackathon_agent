from __future__ import annotations

from .models import AgentContext, HintCandidate, PlannedAction


class HintCandidateGenerator:
    _BASE_SCORES = {
        1: {"zone": 0.95, "head": 0.62, "mouth": 0.58},
        2: {"zone": 0.42, "head": 0.84, "mouth": 0.8},
        3: {"zone": 0.55, "head": 0.9, "mouth": 0.86},
    }

    def generate(
        self,
        context: AgentContext,
        action: PlannedAction,
    ) -> list[HintCandidate]:
        if action.action_type != "issue_hint" or action.hint_level is None:
            return []

        game_state = context.game_state
        base_scores = self._BASE_SCORES[action.hint_level]
        visibility_multiplier = 1.0 if game_state.wolf_state.is_visible else 0.35

        candidates = [
            HintCandidate(
                source_type="zone",
                value=game_state.wolf_state.zone,
                score=round(base_scores["zone"], 2),
                hint_level=action.hint_level,
            ),
            HintCandidate(
                source_type="head",
                value=game_state.wolf_state.head_motion,
                score=round(base_scores["head"] * visibility_multiplier, 2),
                hint_level=action.hint_level,
            ),
            HintCandidate(
                source_type="mouth",
                value=game_state.wolf_state.mouth_state,
                score=round(base_scores["mouth"] * visibility_multiplier, 2),
                hint_level=action.hint_level,
            ),
        ]

        return [candidate for candidate in candidates if candidate.value]
