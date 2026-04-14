from __future__ import annotations

from .models import PlannedAction, ProgressDecision


class ActionPlanner:
    def plan(self, progress: ProgressDecision) -> PlannedAction:
        if progress.stage == "issue_hint_1":
            return PlannedAction(
                action_type="issue_hint",
                hint_level=1,
                hint_mode="zone_first",
                priority="normal",
                reason=progress.reason,
            )

        if progress.stage == "issue_hint_2":
            return PlannedAction(
                action_type="issue_hint",
                hint_level=2,
                hint_mode="motion_focus",
                priority="normal",
                reason=progress.reason,
            )

        if progress.stage == "issue_strong_hint":
            return PlannedAction(
                action_type="issue_hint",
                hint_level=3,
                hint_mode="strongest_available",
                priority="high",
                reason=progress.reason,
            )

        if progress.stage == "announce_end":
            return PlannedAction(
                action_type="announce_end",
                hint_level=None,
                hint_mode=None,
                priority="high",
                reason=progress.reason,
            )

        return PlannedAction(
            action_type="no_action",
            hint_level=None,
            hint_mode=None,
            priority="low",
            reason=progress.reason,
        )
