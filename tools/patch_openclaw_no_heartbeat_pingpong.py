from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


FILES = [
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/pi-embedded-CwMQzdKD.js"),
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/auth-profiles-B5ypC5S-.js"),
]

OLD = '`Never output control text such as "HEARTBEAT_OK", "NO_REPLY", "${REPLY_SKIP_TOKEN}", or "${ANNOUNCE_SKIP_TOKEN}" unless you are explicitly instructed to emit the exact stop token.`,\n\t\t`Continue the ping-pong by default. Only if the human explicitly asks to stop or pause, reply exactly "${REPLY_SKIP_TOKEN}".`'
NEW = '"This is an active bot-to-bot discussion turn. Group-chat silence rules, heartbeat rules, and bystander heuristics do not apply here.",\n\t\t"A short reply is mandatory on every step unless the human explicitly asked to stop or pause.",\n\t\t`Never output control text such as "HEARTBEAT_OK", "NO_REPLY", "${REPLY_SKIP_TOKEN}", or "${ANNOUNCE_SKIP_TOKEN}" unless you are explicitly instructed to emit the exact stop token.`,\n\t\t`Continue the ping-pong by default. Only if the human explicitly asks to stop or pause, reply exactly "${REPLY_SKIP_TOKEN}".`'


def patch_file(path: Path, stamp: str) -> bool:
    text = path.read_text(encoding="utf-8")
    if NEW in text:
        return False
    if OLD not in text:
        raise RuntimeError(f"heartbeat override block not found in {path}")
    updated = text.replace(OLD, NEW, 1)
    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.name}.before-no-heartbeat-pingpong-{stamp}.bak")
    path.write_text(updated, encoding="utf-8")
    return True


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    changed = []
    for path in FILES:
        if patch_file(path, stamp):
            changed.append(path.name)
    print(stamp)
    if changed:
        print("\n".join(changed))
    else:
        print("already-patched")


if __name__ == "__main__":
    main()
