from __future__ import annotations

from datetime import datetime
from pathlib import Path
import shutil


FILES = [
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/pi-embedded-CwMQzdKD.js"),
    Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/auth-profiles-B5ypC5S-.js"),
]

OLD = """\t\t\tif (waitStatus === "timeout") return jsonResult({
\t\t\t\trunId,
\t\t\t\tstatus: "timeout",
\t\t\t\terror: waitError,
\t\t\t\tsessionKey: displayKey
\t\t\t});"""

NEW = """\t\t\tif (waitStatus === "timeout") {
\t\t\t\tstartA2AFlow(void 0, runId);
\t\t\t\treturn jsonResult({
\t\t\t\t\trunId,
\t\t\t\t\tstatus: "timeout",
\t\t\t\t\terror: waitError,
\t\t\t\t\tsessionKey: displayKey
\t\t\t\t});
\t\t\t}"""


def patch_file(path: Path, stamp: str) -> None:
    text = path.read_text(encoding="utf-8")
    if NEW in text:
        return
    if OLD not in text:
        raise RuntimeError(f"target timeout branch not found in {path}")
    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_dir / f"{path.name}.before-timeout-background-{stamp}.bak")
    path.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")


def main() -> None:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for file_path in FILES:
        patch_file(file_path, stamp)
    print(stamp)


if __name__ == "__main__":
    main()
