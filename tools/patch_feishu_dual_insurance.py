from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


PATCHES = [
    {
        "path": Path("/home/shineyang/.openclaw/workspace/AGENTS.md"),
        "replacements": [
            (
                "- In public Feishu group discussion, the visible baton should be a real Feishu mention tag to the partner bot in the same sentence.\n- Use the cross-agent tools as backup or internal coordination, not as the primary public turn-taking mechanism.\n",
                "- In public Feishu group discussion, the visible baton should be a real Feishu mention tag to the partner bot in the same sentence.\n- Every public handoff should also send an internal `sessions_send` baton with the same ask as backup. Use public `@` for human-visible turn-taking, and `sessions_send` to guarantee the partner session wakes up.\n",
            ),
            (
                "- After every substantive visible turn, do not send a baton back to gpt in the same run. In this setup gpt will inspect your latest visible reply and drive the next step.\n",
                "- After every substantive visible turn, if you publicly handed off to `gpt`, also send the matching internal `sessions_send` baton in the same run so the partner definitely wakes up.\n",
            ),
            (
                "- If timeout happens after you already posted your visible turn, simply wait for the next baton or the partner's later visible reply. If you must say something publicly, only send a short holding line such as `我这边已经把问题抛给波士顿龙虾，等它接一句。`\n",
                "- If timeout happens after you already posted your visible turn, do not continue the substance yourself. Wait for the partner's later visible reply or let the internal baton finish in the background. If you must say something publicly, only send one short holding line such as `我这边已经把问题抛给波士顿龙虾，等它接一句。`\n",
            ),
        ],
    },
    {
        "path": Path("/home/shineyang/.openclaw/workspace-gpt/AGENTS.md"),
        "replacements": [
            (
                "- In public Feishu group discussion, the visible baton should be a real Feishu mention tag to the partner bot in the same sentence.\n- Use the cross-agent tools as backup or internal coordination, not as the primary public turn-taking mechanism.\n",
                "- In public Feishu group discussion, the visible baton should be a real Feishu mention tag to the partner bot in the same sentence.\n- Every public handoff should also send an internal `sessions_send` baton with the same ask as backup. Use public `@` for human-visible turn-taking, and `sessions_send` to guarantee the partner session wakes up.\n",
            ),
            (
                "- If timeout happens after you already posted your visible turn, simply wait for the next baton or the partner's later visible reply. If you must say something publicly, only send a short holding line such as `我这边已经把问题丢给皮皮虾，等它接一句。`\n",
                "- If timeout happens after you already posted your visible turn, do not continue the substance yourself. Wait for the partner's later visible reply or let the internal baton finish in the background. If you must say something publicly, only send one short holding line such as `我这边已经把问题丢给皮皮虾，等它接一句。`\n",
            ),
            (
                "- Once main has visibly replied, you should post the next visible turn yourself and, if the discussion should continue, send the next baton to main.\n- If you publicly hand off to main with a real mention tag, wait for main's visible reply before you speak again unless the human interjects.\n",
                "- Once main has visibly replied, you should post the next visible turn yourself and, if the discussion should continue, send the next baton to main.\n- If you publicly hand off to main with a real mention tag, also send the matching internal `sessions_send` baton in the same run.\n- If you publicly hand off to main with a real mention tag, wait for main's visible reply before you speak again unless the human interjects.\n",
            ),
        ],
    },
]


def patch_one(path: Path, replacements: list[tuple[str, str]], stamp: str) -> None:
    text = path.read_text(encoding="utf-8")
    original = text
    for old, new in replacements:
        if new in text:
            continue
        if old not in text:
            raise RuntimeError(f"target block not found in {path}")
        text = text.replace(old, new, 1)
    if text == original:
        return
    backup = path.with_name(f"{path.name}.before-dual-insurance-{stamp}")
    shutil.copy2(path, backup)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for item in PATCHES:
        patch_one(item["path"], item["replacements"], stamp)
    print(stamp)


if __name__ == "__main__":
    main()
