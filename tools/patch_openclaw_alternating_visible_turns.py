from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
import shutil


FILES = [
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/pi-embedded-CwMQzdKD.js"),
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/auth-profiles-B5ypC5S-.js"),
]

CONSTANTS_PATTERN = re.compile(
    r"const DEFAULT_PING_PONG_TURNS = \d+;\nconst MAX_PING_PONG_TURNS = \d+;"
)

FUNCTION_PATTERN = re.compile(
    r"async function runSessionsSendA2AFlow\(params\) \{\n.*?\n\}\n//\#endregion",
    re.DOTALL,
)

LOGGER_PATTERN = re.compile(
    r'const (?P<logger>log\$\d+) = createSubsystemLogger\("agents/sessions-send"\);'
)


def build_function(logger_name: str) -> str:
    return f"""async function runSessionsSendA2AFlow(params) {{
\tconst runContextId = params.waitRunId ?? "unknown";
\ttry {{
\t\tlet primaryReply = params.roundOneReply;
\t\tlet latestReply = params.roundOneReply;
\t\tif (!primaryReply && params.waitRunId) {{
\t\t\tconst waitMs = Math.min(params.announceTimeoutMs, 6e4);
\t\t\tif ((await sessionsSendA2ADeps.callGateway({{
\t\t\t\tmethod: "agent.wait",
\t\t\t\tparams: {{
\t\t\t\t\trunId: params.waitRunId,
\t\t\t\t\ttimeoutMs: waitMs
\t\t\t\t}},
\t\t\t\ttimeoutMs: waitMs + 2e3
\t\t\t}}))?.status === "ok") {{
\t\t\t\tprimaryReply = await readLatestAssistantReply({{ sessionKey: params.targetSessionKey }});
\t\t\t\tlatestReply = primaryReply;
\t\t\t}}
\t\t}}
\t\tif (!latestReply) return;
\t\tconst deliveryTargetCache = new Map();
\t\tconst resolveDeliveryTarget = async (sessionKey, displayKey) => {{
\t\t\tconst cacheKey = `${{sessionKey}}::${{displayKey ?? ""}}`;
\t\t\tif (deliveryTargetCache.has(cacheKey)) return deliveryTargetCache.get(cacheKey) ?? null;
\t\t\tconst target = await resolveAnnounceTarget({{
\t\t\t\tsessionKey,
\t\t\t\tdisplayKey
\t\t\t}});
\t\t\tdeliveryTargetCache.set(cacheKey, target ?? null);
\t\t\treturn target ?? null;
\t\t}};
\t\tconst deliverVisibleTurn = async (sessionKey, displayKey, replyText) => {{
\t\t\tconst directReply = typeof replyText === "string" ? replyText.trim() : "";
\t\t\tconst normalizedDirectReply = directReply.toUpperCase();
\t\t\tif (!directReply || isReplySkip(directReply) || isAnnounceSkip(directReply) || normalizedDirectReply === "NO_REPLY" || normalizedDirectReply === "REPLY_SKIP" || normalizedDirectReply === "ANNOUNCE_SKIP" || normalizedDirectReply.startsWith("HEARTBEAT_")) return;
\t\t\tconst deliveryTarget = await resolveDeliveryTarget(sessionKey, displayKey);
\t\t\tif (!deliveryTarget) return;
\t\t\ttry {{
\t\t\t\tawait sessionsSendA2ADeps.callGateway({{
\t\t\t\t\tmethod: "send",
\t\t\t\t\tparams: {{
\t\t\t\t\t\tto: deliveryTarget.to,
\t\t\t\t\t\tmessage: directReply,
\t\t\t\t\t\tchannel: deliveryTarget.channel,
\t\t\t\t\t\taccountId: deliveryTarget.accountId,
\t\t\t\t\t\tidempotencyKey: crypto$1.randomUUID()
\t\t\t\t\t}},
\t\t\t\t\ttimeoutMs: 1e4
\t\t\t\t}});
\t\t\t}} catch (err) {{
\t\t\t\t{logger_name}.warn("sessions_send direct delivery failed", {{
\t\t\t\t\trunId: runContextId,
\t\t\t\t\tchannel: deliveryTarget.channel,
\t\t\t\t\tto: deliveryTarget.to,
\t\t\t\t\terror: formatErrorMessage(err)
\t\t\t\t}});
\t\t\t}}
\t\t}};
\t\tconst targetAnnounceTarget = await resolveDeliveryTarget(params.targetSessionKey, params.displayKey);
\t\tconst targetChannel = targetAnnounceTarget?.channel ?? "unknown";
\t\tawait deliverVisibleTurn(params.targetSessionKey, params.displayKey, latestReply);
\t\tif (!(params.maxPingPongTurns > 0 && params.requesterSessionKey && params.requesterSessionKey !== params.targetSessionKey)) return;
\t\tlet currentSessionKey = params.requesterSessionKey;
\t\tlet currentDisplayKey = params.requesterSessionKey;
\t\tlet nextSessionKey = params.targetSessionKey;
\t\tlet nextDisplayKey = params.displayKey;
\t\tlet incomingMessage = latestReply;
\t\tfor (let turn = 1; turn <= params.maxPingPongTurns; turn += 1) {{
\t\t\tconst currentRole = currentSessionKey === params.requesterSessionKey ? "requester" : "target";
\t\t\tconst replyPrompt = buildAgentToAgentReplyContext({{
\t\t\t\trequesterSessionKey: params.requesterSessionKey,
\t\t\t\trequesterChannel: params.requesterChannel,
\t\t\t\ttargetSessionKey: params.displayKey,
\t\t\t\ttargetChannel,
\t\t\t\tcurrentRole,
\t\t\t\tturn,
\t\t\t\tmaxTurns: params.maxPingPongTurns
\t\t\t}});
\t\t\tconst replyText = await runAgentStep({{
\t\t\t\tsessionKey: currentSessionKey,
\t\t\t\tmessage: incomingMessage,
\t\t\t\textraSystemPrompt: replyPrompt,
\t\t\t\ttimeoutMs: params.announceTimeoutMs,
\t\t\t\tlane: AGENT_LANE_NESTED,
\t\t\t\tsourceSessionKey: nextSessionKey,
\t\t\t\tsourceChannel: nextSessionKey === params.requesterSessionKey ? params.requesterChannel : targetChannel,
\t\t\t\tsourceTool: "sessions_send"
\t\t\t}});
\t\t\tif (!replyText || isReplySkip(replyText)) break;
\t\t\tlatestReply = replyText;
\t\t\tincomingMessage = replyText;
\t\t\tawait deliverVisibleTurn(currentSessionKey, currentDisplayKey, replyText);
\t\t\tconst swapKey = currentSessionKey;
\t\t\tcurrentSessionKey = nextSessionKey;
\t\t\tnextSessionKey = swapKey;
\t\t\tconst swapDisplayKey = currentDisplayKey;
\t\t\tcurrentDisplayKey = nextDisplayKey;
\t\t\tnextDisplayKey = swapDisplayKey;
\t\t}}
\t}} catch (err) {{
\t\t{logger_name}.warn("sessions_send announce flow failed", {{
\t\t\trunId: runContextId,
\t\t\terror: formatErrorMessage(err)
\t\t}});
\t}}
}}
//#endregion"""


def patch_file(path: Path, stamp: str) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text

    logger_match = LOGGER_PATTERN.search(text)
    if not logger_match:
        raise RuntimeError(f"logger not found in {path}")

    text, count = CONSTANTS_PATTERN.subn(
        "const DEFAULT_PING_PONG_TURNS = 4;\nconst MAX_PING_PONG_TURNS = 8;",
        text,
        count=1,
    )
    if count == 0:
        raise RuntimeError(f"constants block not found in {path}")

    text, count = FUNCTION_PATTERN.subn(build_function(logger_match.group("logger")), text, count=1)
    if count == 0:
        raise RuntimeError(f"runSessionsSendA2AFlow block not found in {path}")

    if text == original:
        return False

    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.name}.before-alternating-visible-turns-{stamp}.bak")
    path.write_text(text, encoding="utf-8")
    return True


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    changed = []
    for file_path in FILES:
        if patch_file(file_path, stamp):
            changed.append(file_path.name)
    print(stamp)
    if changed:
        print("\n".join(changed))
    else:
        print("already-patched")


if __name__ == "__main__":
    main()
