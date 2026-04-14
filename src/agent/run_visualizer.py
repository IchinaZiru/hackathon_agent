from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.agent import GameMasterAgent
from agent.visualizer import write_html_report


def _load_payload(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate an HTML visualization for stub runs.")
    parser.add_argument("stub_paths", nargs="+", help="Path(s) to stub JSON files.")
    parser.add_argument(
        "--output",
        default="agent_stub_report.html",
        help="Output HTML path.",
    )
    args = parser.parse_args(argv)

    agent = GameMasterAgent()
    entries: list[dict] = []
    for stub_path in args.stub_paths:
        path = Path(stub_path)
        result = agent.process(_load_payload(path))
        entries.append(
            {
                "stub_path": str(path),
                "response": result.response,
                "audit_record": result.audit_record,
            }
        )

    output_path = write_html_report(entries, Path(args.output))
    print(output_path.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
