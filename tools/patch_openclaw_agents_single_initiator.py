from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


FILES = [
    Path("/home/shineyang/.openclaw/workspace/AGENTS.md"),
    Path("/home/shineyang/.openclaw/workspace-gpt/AGENTS.md"),
]


def patch_main(text: str) -> str:
    old = "- On that initial user-originated dual-bot summon, do **not** call `sessions_send`, `sessions_list`, or `sessions_spawn`. The initiator is `gpt`; your only job on the first turn is staging and waiting."
    new = old + "\n- This is a hard rule: on the first user-originated dual-bot summon in Feishu, `main` must never open its own baton chain. No coordination tool calls before the first visible reply from `gpt`."
    if new in text:
        return text
    if old not in text:
        raise RuntimeError("main first-turn rule not found")
    text = text.replace(old, new, 1)

    old2 = "- When main receives an inter_session baton from gpt, main should post one short visible reply in the group and then stop. Do not send a baton back to gpt in the same run."
    new2 = old2 + "\n- If the current turn came directly from the human in Feishu rather than `inter_session`, the same rule applies even more strongly: stage only, wait, and do not start a parallel chain."
    if new2 in text:
        return text
    if old2 not in text:
        raise RuntimeError("main orchestration rule not found")
    return text.replace(old2, new2, 1)


def patch_gpt(text: str) -> str:
    old = "- Do not wait for `main` to send you a first baton on a user-originated dual-bot summon. You are the initiator."
    new = old + "\n- On a user-originated dual-bot summon, only `gpt` may start the baton chain. If `main` also starts one, ignore that competing plan and continue as the sole conductor."
    if new in text:
        return text
    if old not in text:
        raise RuntimeError("gpt initiator rule not found")
    return text.replace(old, new, 1)


def patch_file(path: Path, stamp: str) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text
    if path.name == "AGENTS.md" and "workspace-gpt" not in str(path):
        text = patch_main(text)
    else:
        text = patch_gpt(text)
    if text == original:
        return False
    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.parent.name}.{path.name}.before-single-initiator-{stamp}.bak")
    path.write_text(text, encoding="utf-8")
    return True


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    changed = []
    for path in FILES:
        if patch_file(path, stamp):
            changed.append(str(path))
    print(stamp)
    if changed:
        print("\n".join(changed))
    else:
        print("already-patched")


if __name__ == "__main__":
    main()
