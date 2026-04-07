from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import shutil
import sys


ROOT = Path("/home/shineyang/.openclaw")


def clear_entry(agent: str, session_key: str, session_id: str, stamp: str) -> None:
    archive_dir = ROOT / "config-backups" / "cleared-sessions"
    archive_dir.mkdir(parents=True, exist_ok=True)

    session_file = ROOT / "agents" / agent / "sessions" / f"{session_id}.jsonl"
    if session_file.exists():
        shutil.move(str(session_file), archive_dir / f"{session_id}.cleared-{stamp}.jsonl")

    index_path = ROOT / "agents" / agent / "sessions" / "sessions.json"
    data = json.loads(index_path.read_text(encoding="utf-8"))
    data.pop(session_key, None)
    index_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if (len(sys.argv) - 1) % 3 != 0 or len(sys.argv) == 1:
        raise SystemExit("usage: clear_openclaw_sessions.py <agent> <session_key> <session_id> [...]")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    args = sys.argv[1:]
    for i in range(0, len(args), 3):
        clear_entry(args[i], args[i + 1], args[i + 2], stamp)
    print(stamp)


if __name__ == "__main__":
    main()
