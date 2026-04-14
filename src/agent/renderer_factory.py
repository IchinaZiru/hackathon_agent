from __future__ import annotations

from .config import AgentConfig
from .llm_renderer import LLMRenderer
from .renderer_interface import MessageRenderer
from .template_renderer import TemplateRenderer


class RendererFactory:
    def create(self, config: AgentConfig) -> MessageRenderer:
        if config.renderer_mode == "template":
            return self.create_template_renderer(config)

        if config.renderer_mode == "llm":
            if config.llm_enabled and LLMRenderer.is_available():
                return LLMRenderer(config=config)

            if config.fallback_mode == "template":
                return self.create_template_renderer(config)

            raise RuntimeError(
                "LLM renderer requested but it is not available in the current MVP."
            )

        raise ValueError(f"Unsupported renderer_mode: {config.renderer_mode!r}")

    def create_template_renderer(self, config: AgentConfig) -> TemplateRenderer:
        return TemplateRenderer(template_version=config.template_version)
