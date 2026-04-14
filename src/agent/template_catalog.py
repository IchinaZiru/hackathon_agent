from __future__ import annotations

from .models import SelectedHint


class TemplateCatalog:
    _ZONE_LABELS = {
        "river": "水辺エリア",
        "plaza": "広場エリア",
        "park": "公園エリア",
        "forest": "森エリア",
        "lake": "湖の近く",
        "bridge": "橋の近く",
        "station": "駅前エリア",
        "school": "学校の近く",
        "town": "街なかエリア",
        "beach": "海辺エリア",
    }
    _HEAD_LABELS = {
        "up": "上を向く",
        "down": "下を向く",
        "left": "左を向く",
        "right": "右を向く",
    }
    _MOUTH_LABELS = {
        "open": "口を開くしぐさ",
        "closed": "口を閉じるしぐさ",
    }

    def render_hint_body(self, hint: SelectedHint, is_strong: bool) -> str:
        if hint.source_type == "zone":
            return self._render_zone(hint.value, is_strong=is_strong)

        if hint.source_type == "head":
            return self._render_head(hint.value, is_strong=is_strong)

        if hint.source_type == "mouth":
            return self._render_mouth(hint.value, is_strong=is_strong)

        return "人狼に目立つ動きがあります。"

    def _render_zone(self, zone: str, *, is_strong: bool) -> str:
        zone_label = self._ZONE_LABELS.get(zone, f"{zone}エリア")
        if is_strong:
            return f"人狼は今、{zone_label}の近くです。"
        return f"人狼は今、{zone_label}にいます。"

    def _render_head(self, head_motion: str, *, is_strong: bool) -> str:
        head_label = self._HEAD_LABELS.get(head_motion, f"{head_motion}を向く")
        if is_strong:
            return f"人狼は今、{head_label}動きがはっきりしています。"
        return f"人狼は今、{head_label}動きが見えます。"

    def _render_mouth(self, mouth_state: str, *, is_strong: bool) -> str:
        mouth_label = self._MOUTH_LABELS.get(mouth_state, f"{mouth_state}しぐさ")
        if is_strong:
            return f"人狼は今、{mouth_label}がはっきり出ています。"
        return f"人狼は今、{mouth_label}が見えます。"
