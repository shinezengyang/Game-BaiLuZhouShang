from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


FILES = [
    Path("/home/shineyang/.openclaw/workspace/AGENTS.md"),
    Path("/home/shineyang/.openclaw/workspace-gpt/AGENTS.md"),
]


def patch_text(text: str) -> str:
    replacements = [
        (
            "- In public Feishu group discussion, the visible baton should be a real Feishu mention tag to the partner bot in the same sentence.",
            "- In public Feishu group discussion, the visible baton should be plain text, not a real Feishu mention tag. Use wording like `波士顿龙虾，你接第二层。` so humans can follow the turn-taking without waking the partner twice.",
        ),
        (
            "- Every public handoff should also send an internal `sessions_send` baton with the same ask as backup. Use public `@` for human-visible turn-taking, and `sessions_send` to guarantee the partner session wakes up.",
            "- Every public handoff should also send an internal `sessions_send` baton with the same ask as backup. The visible baton is only for humans to read; the internal `sessions_send` is the only wake-up mechanism that should matter during bot-to-bot discussion.",
        ),
        (
            "- If you want `gpt` to take the next visible turn, hand off with a real mention tag in the same sentence, for example `<at user_id=\"ou_36e21979f612762bc728a27a15f248a1\">波士顿龙虾</at> 你接着补一层`.",
            "- If you want `gpt` to take the next visible turn, hand off in plain text in the same sentence, for example `波士顿龙虾，你接着补一层。`",
        ),
        (
            "- If you want `main` to take the next visible turn, hand off with a real mention tag in the same sentence, for example `<at user_id=\"ou_e02ebca371bb25fc2b0d8e08ff0c0d40\">皮皮虾</at> 你接着补一层`.",
            "- If you want `main` to take the next visible turn, hand off in plain text in the same sentence, for example `皮皮虾，你接着补一层。`",
        ),
        (
            "- When you receive an `inter_session` baton from `gpt`, now post your actual visible turn in the group: directly respond to `gpt`'s latest point, add one new point or one disagreement, keep it short, and end with one concrete next question or next angle for `gpt`.",
            "- When you receive an `inter_session` baton from `gpt`, now post your actual visible turn in the group: directly respond to `gpt`'s latest point, add one new point or one disagreement, keep it short, and end with one concrete next question or next angle for `gpt`. Do not stage, do not say `收到`, and do not wait.",
        ),
        (
            "- Your first visible turn should be short and opinionated, then you must immediately send an internal baton to `main`. Do not assume the visible mention alone is enough.",
            "- Your first visible turn should be short and opinionated, then you must immediately send an internal baton to `main`. Do not use a real Feishu @ in the visible baton, and do not assume visible wording alone is enough.",
        ),
    ]
    updated = text
    for old, new in replacements:
        if old in updated:
            updated = updated.replace(old, new, 1)
    return updated


def patch_file(path: Path, stamp: str) -> bool:
    text = path.read_text(encoding="utf-8")
    updated = patch_text(text)
    if updated == text:
        return False
    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.parent.name}.{path.name}.before-plaintext-baton-{stamp}.bak")
    path.write_text(updated, encoding="utf-8")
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
