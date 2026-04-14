from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import Any, Mapping


@dataclass(frozen=True)
class AgentConfig:
    renderer_mode: str = "template"
    template_version: str = "v1"
    llm_enabled: bool = False
    model_version: str = "unconfigured"
    prompt_version: str = "v1"
    fallback_mode: str = "template"

    def validate(self) -> None:
        if self.renderer_mode not in {"template", "llm"}:
            raise ValueError(f"Unsupported renderer_mode: {self.renderer_mode!r}")

        if self.fallback_mode not in {"template", "error"}:
            raise ValueError(f"Unsupported fallback_mode: {self.fallback_mode!r}")

        if not self.template_version:
            raise ValueError("template_version must be a non-empty string")

        if not self.model_version:
            raise ValueError("model_version must be a non-empty string")

        if not self.prompt_version:
            raise ValueError("prompt_version must be a non-empty string")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def load_agent_config(
    overrides: AgentConfig | Mapping[str, Any] | None = None,
) -> AgentConfig:
    if overrides is None:
        config = AgentConfig()
    elif isinstance(overrides, AgentConfig):
        config = overrides
    else:
        unknown_keys = set(overrides) - set(AgentConfig.__dataclass_fields__)
        if unknown_keys:
            unknown = ", ".join(sorted(unknown_keys))
            raise ValueError(f"Unknown config field(s): {unknown}")
        config = replace(AgentConfig(), **dict(overrides))

    config.validate()
    return config
