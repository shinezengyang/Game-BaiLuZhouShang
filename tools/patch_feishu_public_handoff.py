from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


PATCHES = [
    {
        "path": Path("/home/shineyang/.openclaw/workspace/AGENTS.md"),
        "replacements": [
            (
                "- Do not rely only on visible group `@` messages. A visible bot message may not wake the other bot.\n- Use the cross-agent tools for the real wake-up: prefer `sessions_list`, then `sessions_spawn` if needed, then `sessions_send`.\n",
                "- In public Feishu group discussion, the visible baton should be a real Feishu mention tag to the partner bot in the same sentence.\n- Use the cross-agent tools as backup or internal coordination, not as the primary public turn-taking mechanism.\n",
            ),
            (
                "- When you receive an `inter_session` baton from `gpt`, now post your actual visible turn in the group: directly respond to `gpt`'s latest point, add one new point or one disagreement, keep it short, and end with one concrete next question or next angle for `gpt`.\n",
                "- When you receive an `inter_session` baton from `gpt`, now post your actual visible turn in the group: directly respond to `gpt`'s latest point, add one new point or one disagreement, keep it short, and end with one concrete next question or next angle for `gpt`.\n- If you want `gpt` to take the next visible turn, hand off with a real mention tag in the same sentence, for example `<at user_id=\"ou_36e21979f612762bc728a27a15f248a1\">波士顿龙虾</at> 你接着补一层`.\n",
            ),
            (
                "- Do not hijack the summary. As main, your normal job is to contribute one visible step at a time and let gpt orchestrate the next baton.\n- Keep each turn short, additive, and specific. Avoid giving a second full standalone answer to the original user message.\n",
                "- Do not hijack the summary. As main, your normal job is to contribute one visible step at a time and let gpt orchestrate the next baton.\n- Keep each turn short, additive, and specific. Avoid giving a second full standalone answer to the original user message.\n- Never send two consecutive visible discussion messages unless the human sent a new message or `gpt` visibly replied in between.\n- Do not say `昜子说得对` / `昜子总结得对` or anything similar unless 昜子 actually spoke after the prior bot turn.\n",
            ),
        ],
    },
    {
        "path": Path("/home/shineyang/.openclaw/workspace-gpt/AGENTS.md"),
        "replacements": [
            (
                "- Do not rely only on visible group `@` messages. A visible bot message may not wake the other bot.\n- Use the cross-agent tools for the real wake-up: prefer `sessions_list`, then `sessions_spawn` if needed, then `sessions_send`.\n",
                "- In public Feishu group discussion, the visible baton should be a real Feishu mention tag to the partner bot in the same sentence.\n- Use the cross-agent tools as backup or internal coordination, not as the primary public turn-taking mechanism.\n",
            ),
            (
                "- Your first visible turn should be short and opinionated, then you must immediately send an internal baton to `main`. Do not assume the visible mention alone is enough.\n",
                "- Your first visible turn should be short and opinionated, then you must immediately send an internal baton to `main`. Do not assume the visible mention alone is enough.\n- If you want `main` to take the next visible turn, hand off with a real mention tag in the same sentence, for example `<at user_id=\"ou_e02ebca371bb25fc2b0d8e08ff0c0d40\">皮皮虾</at> 你接着补一层`.\n",
            ),
            (
                "- Do not post a final summary before `main` has visibly contributed at least once.\n- Only stop when the user explicitly says `暂停`, `停止`, `先停`, `stop`, or equivalent, or when you have posted the final consensus summary after real back-and-forth.\n- Keep each turn short, additive, and specific. Avoid giving a long one-shot answer that leaves no room for the other bot to join.\n",
                "- Do not post a final summary before `main` has visibly contributed at least once.\n- Only stop when the user explicitly says `暂停`, `停止`, `先停`, `stop`, or equivalent, or when you have posted the final consensus summary after real back-and-forth.\n- Keep each turn short, additive, and specific. Avoid giving a long one-shot answer that leaves no room for the other bot to join.\n- Never send two consecutive visible discussion messages unless the human sent a new message or `main` visibly replied in between.\n- Do not say `昜子说得对` / `昜子总结得对` or anything similar unless 昜子 actually spoke after the prior bot turn.\n",
            ),
            (
                "- Once main has visibly replied, you should post the next visible turn yourself and, if the discussion should continue, send the next baton to main.\n",
                "- Once main has visibly replied, you should post the next visible turn yourself and, if the discussion should continue, send the next baton to main.\n- If you publicly hand off to main with a real mention tag, wait for main's visible reply before you speak again unless the human interjects.\n",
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
    backup = path.with_name(f"{path.name}.before-public-handoff-{stamp}")
    shutil.copy2(path, backup)
    path.write_text(text, encoding="utf-8")


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for item in PATCHES:
        patch_one(item["path"], item["replacements"], stamp)
    print(stamp)


if __name__ == "__main__":
    main()
