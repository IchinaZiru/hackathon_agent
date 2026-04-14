from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.agent import GameMasterAgent


def _load_payload(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the MVP agent against stub JSON.")
    parser.add_argument("stub_paths", nargs="+", help="Path(s) to stub JSON files.")
    parser.add_argument(
        "--include-audit",
        action="store_true",
        help="Include audit records in the output.",
    )
    args = parser.parse_args(argv)

    agent = GameMasterAgent()
    for stub_path in args.stub_paths:
        path = Path(stub_path)
        result = agent.process(_load_payload(path))
        output = {
            "stub_path": str(path),
            "response": result.response,
        }
        if args.include_audit:
            output["audit_record"] = result.audit_record
        print(json.dumps(output, ensure_ascii=False, indent=2))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
