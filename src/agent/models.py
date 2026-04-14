from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class HintHistoryItem:
    hint_type: str
    hint_level: int

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "HintHistoryItem":
        return cls(
            hint_type=str(data["hint_type"]),
            hint_level=int(data["hint_level"]),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "hint_type": self.hint_type,
            "hint_level": self.hint_level,
        }


@dataclass(frozen=True)
class WolfState:
    zone: str
    mouth_state: str
    head_motion: str
    is_visible: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WolfState":
        return cls(
            zone=str(data["zone"]),
            mouth_state=str(data["mouth_state"]),
            head_motion=str(data["head_motion"]),
            is_visible=bool(data["is_visible"]),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "zone": self.zone,
            "mouth_state": self.mouth_state,
            "head_motion": self.head_motion,
            "is_visible": self.is_visible,
        }


@dataclass(frozen=True)
class GameState:
    game_id: str
    round_id: str
    phase: str
    time_elapsed_sec: int
    time_remaining_sec: int
    wolf_player_id: str
    hint_history: tuple[HintHistoryItem, ...]
    wolf_state: WolfState

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GameState":
        history = tuple(
            HintHistoryItem.from_dict(item) for item in data.get("hint_history", [])
        )
        return cls(
            game_id=str(data["game_id"]),
            round_id=str(data["round_id"]),
            phase=str(data["phase"]),
            time_elapsed_sec=int(data["time_elapsed_sec"]),
            time_remaining_sec=int(data["time_remaining_sec"]),
            wolf_player_id=str(data["wolf_player_id"]),
            hint_history=history,
            wolf_state=WolfState.from_dict(data["wolf_state"]),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "game_id": self.game_id,
            "round_id": self.round_id,
            "phase": self.phase,
            "time_elapsed_sec": self.time_elapsed_sec,
            "time_remaining_sec": self.time_remaining_sec,
            "wolf_player_id": self.wolf_player_id,
            "hint_history": [item.to_dict() for item in self.hint_history],
            "wolf_state": self.wolf_state.to_dict(),
        }


@dataclass(frozen=True)
class AgentContext:
    game_state: GameState
    issued_hint_levels: frozenset[int]
    issued_hint_types: frozenset[str]
    latest_hint: HintHistoryItem | None
    total_hint_count: int
    is_endgame: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "game_state": self.game_state.to_dict(),
            "issued_hint_levels": sorted(self.issued_hint_levels),
            "issued_hint_types": sorted(self.issued_hint_types),
            "latest_hint": self.latest_hint.to_dict() if self.latest_hint else None,
            "total_hint_count": self.total_hint_count,
            "is_endgame": self.is_endgame,
        }


@dataclass(frozen=True)
class ProgressDecision:
    stage: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "stage": self.stage,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class PlannedAction:
    action_type: str
    hint_level: int | None
    hint_mode: str | None
    priority: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "action_type": self.action_type,
            "hint_level": self.hint_level,
            "hint_mode": self.hint_mode,
            "priority": self.priority,
            "reason": self.reason,
        }


@dataclass(frozen=True)
class HintCandidate:
    source_type: str
    value: str
    score: float
    hint_level: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_type": self.source_type,
            "value": self.value,
            "score": self.score,
            "hint_level": self.hint_level,
        }


@dataclass(frozen=True)
class SelectedHint:
    source_type: str
    value: str
    hint_level: int
    template_key: str
    score: float

    @classmethod
    def from_candidate(
        cls,
        candidate: HintCandidate,
        template_key: str,
    ) -> "SelectedHint":
        return cls(
            source_type=candidate.source_type,
            value=candidate.value,
            hint_level=candidate.hint_level,
            template_key=template_key,
            score=candidate.score,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_type": self.source_type,
            "value": self.value,
            "hint_level": self.hint_level,
            "template_key": self.template_key,
            "score": self.score,
        }


@dataclass(frozen=True)
class DisplayPolicyDecision:
    message_type: str
    display_style: str
    display_duration_sec: int
    priority: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "message_type": self.message_type,
            "display_style": self.display_style,
            "display_duration_sec": self.display_duration_sec,
            "priority": self.priority,
        }


@dataclass(frozen=True)
class AgentExecutionResult:
    response: dict[str, Any]
    audit_record: dict[str, Any]


@dataclass(frozen=True)
class RenderResult:
    display_text: str
    renderer_name: str
    requested_renderer_name: str
    fallback_used: bool
    fallback_reason: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "display_text": self.display_text,
            "renderer_name": self.renderer_name,
            "requested_renderer_name": self.requested_renderer_name,
            "fallback_used": self.fallback_used,
            "fallback_reason": self.fallback_reason,
        }
