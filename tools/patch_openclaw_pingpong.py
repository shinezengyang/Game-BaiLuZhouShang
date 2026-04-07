from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


FILES = [
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/pi-embedded-CwMQzdKD.js"),
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/auth-profiles-B5ypC5S-.js"),
]

CONSTANT_VARIANTS = [
    """const DEFAULT_PING_PONG_TURNS = 5;
const MAX_PING_PONG_TURNS = 5;""",
    """const DEFAULT_PING_PONG_TURNS = 50;
const MAX_PING_PONG_TURNS = 200;""",
]

TARGET_CONSTANTS = """const DEFAULT_PING_PONG_TURNS = 12;
const MAX_PING_PONG_TURNS = 24;"""

REPLY_CONTEXT_VARIANTS = [
    """function buildAgentToAgentReplyContext(params) {
\treturn [
\t\t"Agent-to-agent reply step:",
\t\t`Current agent: ${params.currentRole === "requester" ? "Agent 1 (requester)" : "Agent 2 (target)"}.`,
\t\t`Turn ${params.turn} of ${params.maxTurns}.`,
\t\t...buildAgentSessionLines(params),
\t\t`If you want to stop the ping-pong, reply exactly "${REPLY_SKIP_TOKEN}".`
\t].filter(Boolean).join("\\n");
}""",
    """function buildAgentToAgentReplyContext(params) {
\treturn [
\t\t"Agent-to-agent reply step:",
\t\t`Current agent: ${params.currentRole === "requester" ? "Agent 1 (requester)" : "Agent 2 (target)"}.`,
\t\t`Turn ${params.turn} of ${params.maxTurns}.`,
\t\t...buildAgentSessionLines(params),
\t\t`If the human explicitly asks to stop or pause, or if you want to stop the ping-pong, reply exactly "${REPLY_SKIP_TOKEN}".`
\t].filter(Boolean).join("\\n");
}""",
    """function buildAgentToAgentReplyContext(params) {
\treturn [
\t\t"Agent-to-agent reply step:",
\t\t`Current agent: ${params.currentRole === "requester" ? "Agent 1 (requester)" : "Agent 2 (target)"}.`,
\t\t`Turn ${params.turn} of ${params.maxTurns}.`,
\t\t...buildAgentSessionLines(params),
\t\t`Continue the ping-pong by default. Only if the human explicitly asks to stop or pause, reply exactly "${REPLY_SKIP_TOKEN}".`
\t].filter(Boolean).join("\\n");
}""",
]

TARGET_REPLY_CONTEXT = """function buildAgentToAgentReplyContext(params) {
\treturn [
\t\t"Agent-to-agent reply step:",
\t\t`Current agent: ${params.currentRole === "requester" ? "Agent 1 (requester)" : "Agent 2 (target)"}.`,
\t\t`Turn ${params.turn} of ${params.maxTurns}.`,
\t\t...buildAgentSessionLines(params),
\t\t"This reply may be posted verbatim in the shared channel.",
\t\t"Speak only as the current bot. Do not role-play as the other bot, the human, or a merged narrator.",
\t\t"Do not call the other bot by your own name and do not attribute your words to another speaker.",
\t\t"Keep the turn short: 1 to 3 sentences, with one concrete response or one new point.",
\t\t`Never output control text such as "HEARTBEAT_OK", "NO_REPLY", "${REPLY_SKIP_TOKEN}", or "${ANNOUNCE_SKIP_TOKEN}" unless you are explicitly instructed to emit the exact stop token.`,
\t\t`Continue the ping-pong by default. Only if the human explicitly asks to stop or pause, reply exactly "${REPLY_SKIP_TOKEN}".`
\t].filter(Boolean).join("\\n");
}"""

DELIVER_FLOW_VARIANTS = [
    """\t\tlet deliveredVisibleTurns = false;
\t\tconst deliverVisibleTurn = async (sessionKey, displayKey, text) => {
\t\t\tconst trimmed = typeof text === "string" ? text.trim() : "";
\t\t\tif (!trimmed || isReplySkip(trimmed) || isAnnounceSkip(trimmed)) return;
\t\t\tconst turnTarget = await resolveAnnounceTarget({
\t\t\t\tsessionKey,
\t\t\t\tdisplayKey
\t\t\t});
\t\t\tif (!turnTarget?.channel || !turnTarget?.to) return;
\t\t\ttry {
\t\t\t\tawait sessionsSendA2ADeps.callGateway({
\t\t\t\t\tmethod: "send",
\t\t\t\t\tparams: {
\t\t\t\t\t\tto: turnTarget.to,
\t\t\t\t\t\tmessage: trimmed,
\t\t\t\t\t\tchannel: turnTarget.channel,
\t\t\t\t\t\taccountId: turnTarget.accountId,
\t\t\t\t\t\tidempotencyKey: crypto$1.randomUUID()
\t\t\t\t\t},
\t\t\t\t\ttimeoutMs: 1e4
\t\t\t\t});
\t\t\t\tdeliveredVisibleTurns = true;
\t\t\t} catch (err) {
\t\t\t\tlog$16.warn("sessions_send visible turn delivery failed", {
\t\t\t\t\trunId: runContextId,
\t\t\t\t\tchannel: turnTarget.channel,
\t\t\t\t\tto: turnTarget.to,
\t\t\t\t\terror: formatErrorMessage(err)
\t\t\t\t});
\t\t\t}
\t\t};""",
]

TARGET_DELIVER_FLOW = """\t\tlet deliveredVisibleTurns = false;
\t\tconst deliverVisibleTurn = async (sessionKey, displayKey, text) => {
\t\t\tconst trimmed = typeof text === "string" ? text.trim() : "";
\t\t\tif (!trimmed || isReplySkip(trimmed) || isAnnounceSkip(trimmed)) return;
\t\t\tconst normalized = trimmed.toUpperCase();
\t\t\tif (normalized === "NO_REPLY" || normalized === "REPLY_SKIP" || normalized === "ANNOUNCE_SKIP" || normalized.startsWith("HEARTBEAT_")) return;
\t\t\tconst turnTarget = await resolveAnnounceTarget({
\t\t\t\tsessionKey,
\t\t\t\tdisplayKey
\t\t\t});
\t\t\tif (!turnTarget?.channel || !turnTarget?.to) return;
\t\t\ttry {
\t\t\t\tawait sessionsSendA2ADeps.callGateway({
\t\t\t\t\tmethod: "send",
\t\t\t\t\tparams: {
\t\t\t\t\t\tto: turnTarget.to,
\t\t\t\t\t\tmessage: trimmed,
\t\t\t\t\t\tchannel: turnTarget.channel,
\t\t\t\t\t\taccountId: turnTarget.accountId,
\t\t\t\t\t\tidempotencyKey: crypto$1.randomUUID()
\t\t\t\t\t},
\t\t\t\t\ttimeoutMs: 1e4
\t\t\t\t});
\t\t\t\tdeliveredVisibleTurns = true;
\t\t\t} catch (err) {
\t\t\t\tlog$16.warn("sessions_send visible turn delivery failed", {
\t\t\t\t\trunId: runContextId,
\t\t\t\t\tchannel: turnTarget.channel,
\t\t\t\t\tto: turnTarget.to,
\t\t\t\t\terror: formatErrorMessage(err)
\t\t\t\t});
\t\t\t}
\t\t};"""


def ensure_replace(text: str, variants: list[str], replacement: str, label: str) -> str:
    if replacement in text:
        return text
    for variant in variants:
        if variant in text:
            return text.replace(variant, replacement, 1)
    raise RuntimeError(f"{label}: expected pattern not found")


def patch_file(path: Path, stamp: str) -> None:
    text = path.read_text(encoding="utf-8")
    original = text

    text = ensure_replace(text, CONSTANT_VARIANTS, TARGET_CONSTANTS, "constants")
    text = ensure_replace(text, REPLY_CONTEXT_VARIANTS, TARGET_REPLY_CONTEXT, "reply context")
    text = ensure_replace(text, DELIVER_FLOW_VARIANTS, TARGET_DELIVER_FLOW, "visible turn filter")

    if text == original:
        raise RuntimeError(f"no changes applied to {path}")

    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.name}.before-a2a-safety-{stamp}.bak")
    path.write_text(text, encoding="utf-8")


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for file_path in FILES:
        patch_file(file_path, stamp)
    print(stamp)


if __name__ == "__main__":
    main()
