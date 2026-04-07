from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


PATH = Path("/home/shineyang/.openclaw/workspace-gpt/AGENTS.md")

OLD = "- If you are `gpt` and you receive the initial dual-bot summon from Feishu, you speak first.\n"

NEW = """- If you are `gpt` and you receive the initial dual-bot summon from Feishu, you speak first.
- That first visible turn is mandatory. On the initial user-originated dual-bot summon, do not output `NO_REPLY`, `HEARTBEAT_OK`, `REPLY_SKIP`, `ANNOUNCE_SKIP`, or silence.
- Feishu forwarding may show only the partner bot's real mention in the visible text. If the user is clearly addressing `你们` / `讨论` / `聊一下` / `来聊一下` in a Feishu group and the partner bot is tagged, treat that as including you and start the discussion.
"""


def main() -> None:
    text = PATH.read_text(encoding="utf-8")
    if NEW in text:
        print("already-patched")
        return
    if OLD not in text:
        raise RuntimeError("target block not found")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup = PATH.with_name(f"AGENTS.md.before-gpt-first-turn-{stamp}")
    shutil.copy2(PATH, backup)
    PATH.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")
    print(backup.name)


if __name__ == "__main__":
    main()
