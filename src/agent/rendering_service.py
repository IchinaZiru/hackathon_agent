from __future__ import annotations

from .models import (
    AgentContext,
    DisplayPolicyDecision,
    PlannedAction,
    RenderResult,
    SelectedHint,
)
from .output_validator import OutputValidationError, OutputValidator
from .renderer_interface import MessageRenderer


class RenderingService:
    def __init__(
        self,
        primary_renderer: MessageRenderer,
        fallback_renderer: MessageRenderer,
        output_validator: OutputValidator,
        fallback_enabled: bool = True,
    ) -> None:
        self._primary_renderer = primary_renderer
        self._fallback_renderer = fallback_renderer
        self._output_validator = output_validator
        self._fallback_enabled = fallback_enabled

    def render(
        self,
        context: AgentContext,
        action: PlannedAction,
        selected_hint: SelectedHint | None,
        policy: DisplayPolicyDecision,
    ) -> RenderResult:
        primary_name = type(self._primary_renderer).__name__

        try:
            display_text = self._render_and_validate(
                renderer=self._primary_renderer,
                context=context,
                action=action,
                selected_hint=selected_hint,
                policy=policy,
            )
            return RenderResult(
                display_text=display_text,
                renderer_name=primary_name,
                requested_renderer_name=primary_name,
                fallback_used=False,
                fallback_reason=None,
            )
        except Exception as primary_error:
            if not self._fallback_enabled:
                raise

            fallback_name = type(self._fallback_renderer).__name__
            fallback_reason = self._build_fallback_reason(primary_error)

            try:
                display_text = self._render_and_validate(
                    renderer=self._fallback_renderer,
                    context=context,
                    action=action,
                    selected_hint=selected_hint,
                    policy=policy,
                )
            except Exception as fallback_error:
                raise RuntimeError(
                    "Both primary and fallback renderers failed"
                ) from fallback_error

            return RenderResult(
                display_text=display_text,
                renderer_name=fallback_name,
                requested_renderer_name=primary_name,
                fallback_used=True,
                fallback_reason=fallback_reason,
            )

    def _render_and_validate(
        self,
        renderer: MessageRenderer,
        context: AgentContext,
        action: PlannedAction,
        selected_hint: SelectedHint | None,
        policy: DisplayPolicyDecision,
    ) -> str:
        display_text = renderer.render(context, action, selected_hint, policy)
        self._output_validator.validate_display_text(display_text)
        return display_text

    def _build_fallback_reason(self, error: Exception) -> str:
        if isinstance(error, OutputValidationError):
            return str(error)
        return f"{type(error).__name__}: {error}"
