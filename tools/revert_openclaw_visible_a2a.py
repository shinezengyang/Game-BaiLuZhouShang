from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


FILES = [
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/pi-embedded-CwMQzdKD.js"),
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/auth-profiles-B5ypC5S-.js"),
]

CURRENT_VISIBLE_BLOCK = """\t\tlet deliveredVisibleTurns = false;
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
\t\t};
\t\tawait deliverVisibleTurn(params.targetSessionKey, params.displayKey, latestReply);
\t\tif (params.maxPingPongTurns > 0 && params.requesterSessionKey && params.requesterSessionKey !== params.targetSessionKey) {
\t\t\tlet currentSessionKey = params.requesterSessionKey;
\t\t\tlet nextSessionKey = params.targetSessionKey;
\t\t\tlet incomingMessage = latestReply;
\t\t\tfor (let turn = 1; turn <= params.maxPingPongTurns; turn += 1) {
\t\t\t\tconst currentRole = currentSessionKey === params.requesterSessionKey ? "requester" : "target";
\t\t\t\tconst replyPrompt = buildAgentToAgentReplyContext({
\t\t\t\t\trequesterSessionKey: params.requesterSessionKey,
\t\t\t\t\trequesterChannel: params.requesterChannel,
\t\t\t\t\ttargetSessionKey: params.displayKey,
\t\t\t\t\ttargetChannel,
\t\t\t\t\tcurrentRole,
\t\t\t\t\tturn,
\t\t\t\t\tmaxTurns: params.maxPingPongTurns
\t\t\t\t});
\t\t\t\tconst replyText = await runAgentStep({
\t\t\t\t\tsessionKey: currentSessionKey,
\t\t\t\t\tmessage: incomingMessage,
\t\t\t\t\textraSystemPrompt: replyPrompt,
\t\t\t\t\ttimeoutMs: params.announceTimeoutMs,
\t\t\t\t\tlane: AGENT_LANE_NESTED,
\t\t\t\t\tsourceSessionKey: nextSessionKey,
\t\t\t\t\tsourceChannel: nextSessionKey === params.requesterSessionKey ? params.requesterChannel : targetChannel,
\t\t\t\t\tsourceTool: "sessions_send"
\t\t\t\t});
\t\t\t\tif (!replyText || isReplySkip(replyText)) break;
\t\t\t\tlatestReply = replyText;
\t\t\t\tincomingMessage = replyText;
\t\t\t\tawait deliverVisibleTurn(currentSessionKey, currentSessionKey, replyText);
\t\t\t\tconst swap = currentSessionKey;
\t\t\t\tcurrentSessionKey = nextSessionKey;
\t\t\t\tnextSessionKey = swap;
\t\t\t}
\t\t}
\t\tif (deliveredVisibleTurns) return;
\t\tconst announcePrompt = buildAgentToAgentAnnounceContext({"""

TARGET_VISIBLE_BLOCK = """\t\tif (params.maxPingPongTurns > 0 && params.requesterSessionKey && params.requesterSessionKey !== params.targetSessionKey) {
\t\t\tlet currentSessionKey = params.requesterSessionKey;
\t\t\tlet nextSessionKey = params.targetSessionKey;
\t\t\tlet incomingMessage = latestReply;
\t\t\tfor (let turn = 1; turn <= params.maxPingPongTurns; turn += 1) {
\t\t\t\tconst currentRole = currentSessionKey === params.requesterSessionKey ? "requester" : "target";
\t\t\t\tconst replyPrompt = buildAgentToAgentReplyContext({
\t\t\t\t\trequesterSessionKey: params.requesterSessionKey,
\t\t\t\t\trequesterChannel: params.requesterChannel,
\t\t\t\t\ttargetSessionKey: params.displayKey,
\t\t\t\t\ttargetChannel,
\t\t\t\t\tcurrentRole,
\t\t\t\t\tturn,
\t\t\t\t\tmaxTurns: params.maxPingPongTurns
\t\t\t\t});
\t\t\t\tconst replyText = await runAgentStep({
\t\t\t\t\tsessionKey: currentSessionKey,
\t\t\t\t\tmessage: incomingMessage,
\t\t\t\t\textraSystemPrompt: replyPrompt,
\t\t\t\t\ttimeoutMs: params.announceTimeoutMs,
\t\t\t\t\tlane: AGENT_LANE_NESTED,
\t\t\t\t\tsourceSessionKey: nextSessionKey,
\t\t\t\t\tsourceChannel: nextSessionKey === params.requesterSessionKey ? params.requesterChannel : targetChannel,
\t\t\t\t\tsourceTool: "sessions_send"
\t\t\t\t});
\t\t\t\tif (!replyText || isReplySkip(replyText)) break;
\t\t\t\tlatestReply = replyText;
\t\t\t\tincomingMessage = replyText;
\t\t\t\tconst swap = currentSessionKey;
\t\t\t\tcurrentSessionKey = nextSessionKey;
\t\t\t\tnextSessionKey = swap;
\t\t\t}
\t\t}
\t\tconst announcePrompt = buildAgentToAgentAnnounceContext({"""

CURRENT_TIMEOUT_BRANCH = """\t\t\tif (waitStatus === "timeout") {
\t\t\t\tstartA2AFlow(void 0, runId);
\t\t\t\treturn jsonResult({
\t\t\t\t\trunId,
\t\t\t\t\tstatus: "timeout",
\t\t\t\t\terror: waitError,
\t\t\t\t\tsessionKey: displayKey
\t\t\t\t});
\t\t\t}"""

TARGET_TIMEOUT_BRANCH = """\t\t\tif (waitStatus === "timeout") return jsonResult({
\t\t\t\trunId,
\t\t\t\tstatus: "timeout",
\t\t\t\terror: waitError,
\t\t\t\tsessionKey: displayKey
\t\t\t});"""


def patch_file(path: Path, stamp: str) -> None:
    text = path.read_text(encoding="utf-8")
    original = text

    if CURRENT_VISIBLE_BLOCK in text:
        text = text.replace(CURRENT_VISIBLE_BLOCK, TARGET_VISIBLE_BLOCK, 1)
    if CURRENT_TIMEOUT_BRANCH in text:
        text = text.replace(CURRENT_TIMEOUT_BRANCH, TARGET_TIMEOUT_BRANCH, 1)

    if text == original:
        raise RuntimeError(f"no changes applied to {path}")

    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.name}.before-visible-a2a-revert-{stamp}.bak")
    path.write_text(text, encoding="utf-8")


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for file_path in FILES:
        patch_file(file_path, stamp)
    print(stamp)


if __name__ == "__main__":
    main()
