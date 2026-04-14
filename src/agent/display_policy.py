from __future__ import annotations

from .models import DisplayPolicyDecision, PlannedAction, SelectedHint


class DisplayPolicy:
    def decide(
        self,
        action: PlannedAction,
        selected_hint: SelectedHint | None,
    ) -> DisplayPolicyDecision:
        if action.action_type == "announce_end":
            return DisplayPolicyDecision(
                message_type="announce_end",
                display_style="highlight",
                display_duration_sec=4,
                priority="high",
            )

        if action.action_type == "no_action":
            return DisplayPolicyDecision(
                message_type="none",
                display_style="hidden",
                display_duration_sec=0,
                priority="low",
            )

        if selected_hint and selected_hint.hint_level == 3:
            return DisplayPolicyDecision(
                message_type="strong_hint",
                display_style="highlight",
                display_duration_sec=6,
                priority="high",
            )

        return DisplayPolicyDecision(
            message_type="hint",
            display_style="normal_hint",
            display_duration_sec=5,
            priority="normal",
        )
