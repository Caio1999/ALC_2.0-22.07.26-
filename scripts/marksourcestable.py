from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, help="Nome canonico da fonte")
    parser.add_argument("--status", default="stable", help="Status desejado")
    args = parser.parse_args()

    state_dir = Path("snapshot")
    state_dir.mkdir(parents=True, exist_ok=True)

    state_path = state_dir / "source_status.json"

    if state_path.exists():
        data = json.loads(state_path.read_text(encoding="utf-8"))
    else:
        data = {}

    data[args.source] = {
        "status": args.status,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }

    state_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"OK status atualizado: {args.source} -> {args.status}")
    print(f"OK arquivo salvo em {state_path}")


if __name__ == "__main__":
    main()
