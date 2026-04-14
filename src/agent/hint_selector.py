from __future__ import annotations

from .models import AgentContext, HintCandidate, PlannedAction, SelectedHint


class HintSelector:
    def select(
        self,
        context: AgentContext,
        candidates: list[HintCandidate],
        action: PlannedAction,
    ) -> SelectedHint | None:
        if not candidates or action.hint_level is None:
            return None

        used_types = context.issued_hint_types

        if action.hint_level == 1:
            source_priority = {"zone": 3, "head": 2, "mouth": 1}
        elif action.hint_level == 2:
            source_priority = {"head": 3, "mouth": 2, "zone": 1}
        else:
            source_priority = {"head": 3, "mouth": 2, "zone": 1}

        def rank(candidate: HintCandidate) -> tuple[int, int, float, str]:
            unseen_bonus = 1 if candidate.source_type not in used_types else 0
            return (
                unseen_bonus,
                source_priority.get(candidate.source_type, 0),
                candidate.score,
                candidate.source_type,
            )

        selected_candidate = max(candidates, key=rank)
        template_key = self._build_template_key(selected_candidate, action)
        return SelectedHint.from_candidate(selected_candidate, template_key)

    def _build_template_key(
        self,
        candidate: HintCandidate,
        action: PlannedAction,
    ) -> str:
        prefix = "strong" if action.hint_level == 3 else "hint"
        return f"{prefix}.{candidate.source_type}.{candidate.value}"
