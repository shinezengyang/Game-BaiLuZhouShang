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
    r'const DEFAULT_PING_PONG_TURNS = \d+;\nconst MAX_PING_PONG_TURNS = \d+;'
)

DIRECT_BLOCK_PATTERN = re.compile(
    r'\t\tconst directReply = typeof latestReply === "string" \? latestReply\.trim\(\) : "";\n'
    r'\t\tconst normalizedDirectReply = directReply\.toUpperCase\(\);\n'
    r'\t\tif \(announceTarget && directReply && !isReplySkip\(directReply\) && !isAnnounceSkip\(directReply\) && normalizedDirectReply !== "NO_REPLY" && normalizedDirectReply !== "REPLY_SKIP" && normalizedDirectReply !== "ANNOUNCE_SKIP" && !normalizedDirectReply\.startsWith\("HEARTBEAT_"\)\) try \{\n'
    r'.*?'
    r'\t\t\} catch \(err\) \{\n'
    r'\t\t\t(?P<logger>log\$\d+)\.warn\("sessions_send direct delivery failed", \{\n'
    r'\t\t\t\trunId: runContextId,\n'
    r'\t\t\t\tchannel: announceTarget\.channel,\n'
    r'\t\t\t\tto: announceTarget\.to,\n'
    r'\t\t\t\terror: formatErrorMessage\(err\)\n'
    r'\t\t\t\}\);\n'
    r'\t\t\}',
    re.DOTALL,
)


def build_direct_block(logger_name: str) -> str:
    return (
        '\t\tconst directReply = typeof latestReply === "string" ? latestReply.trim() : "";\n'
        '\t\tconst normalizedDirectReply = directReply.toUpperCase();\n'
        '\t\tif (announceTarget && directReply && !isReplySkip(directReply) && !isAnnounceSkip(directReply) && normalizedDirectReply !== "NO_REPLY" && normalizedDirectReply !== "REPLY_SKIP" && normalizedDirectReply !== "ANNOUNCE_SKIP" && !normalizedDirectReply.startsWith("HEARTBEAT_")) try {\n'
        '\t\t\tawait sessionsSendA2ADeps.callGateway({\n'
        '\t\t\t\tmethod: "send",\n'
        '\t\t\t\tparams: {\n'
        '\t\t\t\t\tto: announceTarget.to,\n'
        '\t\t\t\t\tmessage: directReply,\n'
        '\t\t\t\t\tchannel: announceTarget.channel,\n'
        '\t\t\t\t\taccountId: announceTarget.accountId,\n'
        '\t\t\t\t\tidempotencyKey: crypto$1.randomUUID()\n'
        '\t\t\t\t},\n'
        '\t\t\t\ttimeoutMs: 1e4\n'
        '\t\t\t});\n'
        '\t\t} catch (err) {\n'
        f'\t\t\t{logger_name}.warn("sessions_send direct delivery failed", {{\n'
        '\t\t\t\trunId: runContextId,\n'
        '\t\t\t\tchannel: announceTarget.channel,\n'
        '\t\t\t\tto: announceTarget.to,\n'
        '\t\t\t\terror: formatErrorMessage(err)\n'
        '\t\t\t});\n'
        '\t\t}'
    )


def normalize_known_malformed_direct_delivery(text: str) -> str:
    return text.replace(
        '\n\t\t});\n\t\t}\n\t\t} catch (err) {',
        '\n\t\t}\n\t\t} catch (err) {',
    )


def patch_constants(text: str, path: Path) -> str:
    replacement = "const DEFAULT_PING_PONG_TURNS = 0;\nconst MAX_PING_PONG_TURNS = 4;"
    updated, count = CONSTANTS_PATTERN.subn(replacement, text, count=1)
    if count == 0:
        raise RuntimeError(f"constants block not found in {path}")
    return updated


def patch_delivery_block(text: str, path: Path) -> str:
    direct_match = DIRECT_BLOCK_PATTERN.search(text)
    if direct_match:
        return (
            text[: direct_match.start()]
            + build_direct_block(direct_match.group("logger"))
            + text[direct_match.end() :]
        )
    start_marker = '\t\tconst announcePrompt = buildAgentToAgentAnnounceContext({'
    end_marker = '\t\t} catch (err) {\n'
    logger_pattern = re.compile(
        r'\t\t\t(?P<logger>log\$\d+)\.warn\("sessions_send announce delivery failed", \{'
    )
    start = text.find(start_marker)
    if start != -1:
        catch_start = text.find(end_marker, start)
        if catch_start != -1:
            catch_end = text.find('\t\t}', catch_start + len(end_marker))
            if catch_end != -1:
                catch_end += len('\t\t}')
                block = text[start:catch_end]
                logger_match = logger_pattern.search(block)
                if logger_match:
                    return (
                        text[:start]
                        + build_direct_block(logger_match.group("logger"))
                        + text[catch_end:]
                    )
    raise RuntimeError(f"announce/direct block not found in {path}")


def patch_file(path: Path, stamp: str) -> bool:
    text = path.read_text(encoding="utf-8")
    original = text

    text = patch_constants(text, path)
    text = normalize_known_malformed_direct_delivery(text)
    text = patch_delivery_block(text, path)

    if text == original:
        return False

    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.name}.before-direct-visible-delivery-{stamp}.bak")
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
