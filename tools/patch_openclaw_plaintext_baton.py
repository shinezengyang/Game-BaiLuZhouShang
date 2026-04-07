from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
import shutil


FILES = [
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/pi-embedded-CwMQzdKD.js"),
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/auth-profiles-B5ypC5S-.js"),
]

OLD = '"Keep the turn short: 1 to 3 sentences, with one concrete response or one new point.",'
NEW = '"Exactly one visible turn per step. Do not stage, do not say \\"收到\\", do not say \\"等它先说\\", and do not add a second follow-up in the same step.",\n\t\t"Keep the turn tight: 1 to 2 short sentences, or at most 2 short bullets, with one concrete response or one new point.",\n\t\t"Do not use real Feishu mention tags or @ syntax inside ping-pong turns. Address the partner in plain text only, for example: 皮皮虾，你接第二层。",'


def patch_file(path: Path, stamp: str) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text
    if NEW in text:
        return False
    if OLD not in text:
        raise RuntimeError(f"prompt line not found in {path}")
    text = text.replace(OLD, NEW, 1)
    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.name}.before-plaintext-baton-{stamp}.bak")
    path.write_text(text, encoding="utf-8")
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
