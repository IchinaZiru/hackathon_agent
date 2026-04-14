from __future__ import annotations

from typing import Any

from .action_planner import ActionPlanner
from .audit_logger import AuditLogger
from .config import AgentConfig, load_agent_config
from .context_builder import ContextBuilder
from .display_policy import DisplayPolicy
from .hint_candidate_generator import HintCandidateGenerator
from .hint_selector import HintSelector
from .models import AgentExecutionResult, GameState
from .input_validator import InputValidator
from .output_validator import OutputValidator
from .progress_controller import ProgressController
from .renderer_factory import RendererFactory
from .renderer_interface import MessageRenderer
from .rendering_service import RenderingService
from .response_builder import ResponseBuilder


class GameMasterAgent:
    def __init__(
        self,
        config: AgentConfig | None = None,
        input_validator: InputValidator | None = None,
        context_builder: ContextBuilder | None = None,
        progress_controller: ProgressController | None = None,
        action_planner: ActionPlanner | None = None,
        hint_candidate_generator: HintCandidateGenerator | None = None,
        hint_selector: HintSelector | None = None,
        display_policy: DisplayPolicy | None = None,
        renderer_factory: RendererFactory | None = None,
        renderer: MessageRenderer | None = None,
        output_validator: OutputValidator | None = None,
        rendering_service: RenderingService | None = None,
        response_builder: ResponseBuilder | None = None,
        audit_logger: AuditLogger | None = None,
    ) -> None:
        self._config = load_agent_config(config)
        self._input_validator = input_validator or InputValidator()
        self._context_builder = context_builder or ContextBuilder()
        self._progress_controller = progress_controller or ProgressController()
        self._action_planner = action_planner or ActionPlanner()
        self._hint_candidate_generator = (
            hint_candidate_generator or HintCandidateGenerator()
        )
        self._hint_selector = hint_selector or HintSelector()
        self._display_policy = display_policy or DisplayPolicy()
        self._renderer_factory = renderer_factory or RendererFactory()
        self._renderer = renderer or self._renderer_factory.create(self._config)
        self._fallback_renderer = self._renderer_factory.create_template_renderer(
            self._config
        )
        self._output_validator = output_validator or OutputValidator()
        self._rendering_service = rendering_service or RenderingService(
            primary_renderer=self._renderer,
            fallback_renderer=self._fallback_renderer,
            output_validator=self._output_validator,
            fallback_enabled=self._config.fallback_mode == "template",
        )
        self._response_builder = response_builder or ResponseBuilder()
        self._audit_logger = audit_logger or AuditLogger()

    def process(self, payload: dict[str, Any]) -> AgentExecutionResult:
        self._input_validator.validate(payload)
        game_state = GameState.from_dict(payload)
        context = self._context_builder.build(game_state)
        progress = self._progress_controller.decide(context)
        action = self._action_planner.plan(progress)
        candidates = self._hint_candidate_generator.generate(context, action)
        selected_hint = self._hint_selector.select(
            context,
            candidates,
            action,
        )
        policy = self._display_policy.decide(action, selected_hint)
        render_result = self._rendering_service.render(
            context,
            action,
            selected_hint,
            policy,
        )
        response = self._response_builder.build(
            context,
            action,
            selected_hint,
            policy,
            render_result.display_text,
        )
        audit_record = self._audit_logger.build_record(
            context=context,
            config=self._config,
            progress=progress,
            action=action,
            candidates=candidates,
            selected_hint=selected_hint,
            policy=policy,
            response=response,
            render_result=render_result,
        )
        return AgentExecutionResult(response=response, audit_record=audit_record)
