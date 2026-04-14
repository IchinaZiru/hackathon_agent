from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any


def build_html_report(entries: list[dict[str, Any]]) -> str:
    cards = "\n".join(_build_entry_card(entry) for entry in entries)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Agent Stub Visualizer</title>
  <style>
    :root {{
      --bg: #f6f2e8;
      --panel: #fffaf0;
      --ink: #1f2933;
      --muted: #5b6770;
      --line: #d8cfc0;
      --accent: #1d6b57;
      --accent-soft: #d8efe7;
      --warn: #8a4b16;
      --warn-soft: #fde8d5;
      --mono-bg: #f1ece1;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 32px 20px 56px;
      background:
        radial-gradient(circle at top right, #e8f3ef 0, transparent 28%),
        radial-gradient(circle at left center, #f8e7d3 0, transparent 24%),
        var(--bg);
      color: var(--ink);
      font-family: "Yu Gothic UI", "Hiragino Sans", sans-serif;
    }}
    .wrap {{
      max-width: 1100px;
      margin: 0 auto;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 32px;
      line-height: 1.1;
    }}
    .lead {{
      margin: 0 0 28px;
      color: var(--muted);
    }}
    .grid {{
      display: grid;
      gap: 18px;
    }}
    .card {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 18px;
      padding: 20px;
      box-shadow: 0 12px 30px rgba(31, 41, 51, 0.06);
    }}
    .head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px 14px;
      margin-bottom: 14px;
    }}
    .path {{
      font-size: 20px;
      font-weight: 700;
    }}
    .chip {{
      display: inline-flex;
      align-items: center;
      padding: 5px 10px;
      border-radius: 999px;
      background: var(--accent-soft);
      color: var(--accent);
      font-size: 13px;
      font-weight: 700;
    }}
    .chip.warn {{
      background: var(--warn-soft);
      color: var(--warn);
    }}
    .hero {{
      margin: 16px 0 18px;
      padding: 16px 18px;
      border-radius: 14px;
      background: linear-gradient(135deg, #fff, #f4fbf8);
      border: 1px solid #dce8e3;
    }}
    .hero-label {{
      font-size: 12px;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.08em;
      margin-bottom: 8px;
    }}
    .hero-text {{
      font-size: 24px;
      line-height: 1.35;
      font-weight: 700;
    }}
    .sections {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 14px;
      margin-bottom: 14px;
    }}
    .section {{
      padding: 14px;
      border-radius: 14px;
      background: #fff;
      border: 1px solid var(--line);
    }}
    .section h2 {{
      margin: 0 0 10px;
      font-size: 14px;
    }}
    .kv {{
      display: grid;
      grid-template-columns: 110px 1fr;
      gap: 6px 10px;
      font-size: 14px;
    }}
    .k {{
      color: var(--muted);
    }}
    .candidates {{
      margin: 0;
      padding: 0;
      list-style: none;
      display: grid;
      gap: 8px;
    }}
    .candidate {{
      padding: 10px 12px;
      border-radius: 12px;
      background: var(--mono-bg);
      display: flex;
      justify-content: space-between;
      gap: 8px;
      font-size: 14px;
    }}
    .meta {{
      color: var(--muted);
    }}
    details {{
      margin-top: 12px;
    }}
    summary {{
      cursor: pointer;
      color: var(--muted);
      font-weight: 700;
    }}
    pre {{
      margin: 10px 0 0;
      padding: 14px;
      overflow: auto;
      border-radius: 14px;
      background: var(--mono-bg);
      border: 1px solid var(--line);
      font-size: 13px;
      line-height: 1.45;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Agent Stub Visualizer</h1>
    <p class="lead">stub入力から最終レスポンスと判断ログを追うための簡易レポートです。</p>
    <div class="grid">
      {cards}
    </div>
  </div>
</body>
</html>
"""


def write_html_report(entries: list[dict[str, Any]], output_path: Path) -> Path:
    output_path.write_text(build_html_report(entries), encoding="utf-8")
    return output_path


def _build_entry_card(entry: dict[str, Any]) -> str:
    response = entry["response"]
    audit = entry["audit_record"]
    fallback = audit["fallback"]
    candidates = audit["candidates"]
    selected_hint = audit["selected_hint"] or {}
    context = audit["context"]["game_state"]
    chips = [
        _chip(response["message_type"]),
        _chip(f'action={response["action_type"]}'),
        _chip(f'hint={audit["selected_hint_source"] or "none"}'),
    ]
    if fallback["used"]:
        chips.append(_chip("fallback", warn=True))

    candidate_markup = "\n".join(
        f'<li class="candidate"><span>{html.escape(item["source_type"])}: '
        f'{html.escape(str(item["value"]))}</span><span class="meta">score {item["score"]}</span></li>'
        for item in candidates
    )
    return f"""
    <section class="card">
      <div class="head">
        <div class="path">{html.escape(entry["stub_path"])}</div>
        {"".join(chips)}
      </div>
      <div class="hero">
        <div class="hero-label">Display Text</div>
        <div class="hero-text">{html.escape(response["display_text"])}</div>
      </div>
      <div class="sections">
        <div class="section">
          <h2>Input</h2>
          <div class="kv">
            <div class="k">phase</div><div>{html.escape(context["phase"])}</div>
            <div class="k">elapsed</div><div>{context["time_elapsed_sec"]} sec</div>
            <div class="k">zone</div><div>{html.escape(context["wolf_state"]["zone"])}</div>
            <div class="k">head</div><div>{html.escape(context["wolf_state"]["head_motion"])}</div>
            <div class="k">mouth</div><div>{html.escape(context["wolf_state"]["mouth_state"])}</div>
          </div>
        </div>
        <div class="section">
          <h2>Decision</h2>
          <div class="kv">
            <div class="k">progress</div><div>{html.escape(audit["progress"]["stage"])}</div>
            <div class="k">reason</div><div>{html.escape(response["reason"])}</div>
            <div class="k">renderer</div><div>{html.escape(audit["renderer"])}</div>
            <div class="k">fallback</div><div>{'yes' if audit["fallback_used"] else 'no'}</div>
            <div class="k">template</div><div>{html.escape(audit["template_version"])}</div>
          </div>
        </div>
        <div class="section">
          <h2>Selected Hint</h2>
          <div class="kv">
            <div class="k">source</div><div>{html.escape(str(selected_hint.get("source_type", "-")))}</div>
            <div class="k">value</div><div>{html.escape(str(selected_hint.get("value", "-")))}</div>
            <div class="k">level</div><div>{html.escape(str(selected_hint.get("hint_level", "-")))}</div>
            <div class="k">template</div><div>{html.escape(str(selected_hint.get("template_key", "-")))}</div>
          </div>
        </div>
      </div>
      <div class="section">
        <h2>Candidates</h2>
        <ul class="candidates">{candidate_markup}</ul>
      </div>
      <details>
        <summary>Raw JSON</summary>
        <pre>{html.escape(json.dumps(entry, ensure_ascii=False, indent=2))}</pre>
      </details>
    </section>
    """


def _chip(text: str, warn: bool = False) -> str:
    class_name = "chip warn" if warn else "chip"
    return f'<span class="{class_name}">{html.escape(text)}</span>'
