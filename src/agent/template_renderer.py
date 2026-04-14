from __future__ import annotations

from .models import AgentContext, DisplayPolicyDecision, PlannedAction, SelectedHint
from .renderer_interface import MessageRenderer
from .template_catalog import TemplateCatalog


class TemplateRenderer(MessageRenderer):
    renderer_mode = "template"

    def __init__(
        self,
        template_version: str = "v1",
        catalog: TemplateCatalog | None = None,
    ) -> None:
        self.template_version = template_version
        self._catalog = catalog or TemplateCatalog()

    def render(
        self,
        context: AgentContext,
        action: PlannedAction,
        selected_hint: SelectedHint | None,
        policy: DisplayPolicyDecision,
    ) -> str:
        if action.action_type == "announce_end":
            return "終了です。投票に進んでください。"

        if action.action_type == "no_action" or selected_hint is None:
            return "表示なし"

        is_strong = policy.message_type == "strong_hint"
        prefix = "強ヒントです。" if is_strong else "ヒントです。"
        body = self._catalog.render_hint_body(selected_hint, is_strong=is_strong)
        return f"{prefix}{body}"
