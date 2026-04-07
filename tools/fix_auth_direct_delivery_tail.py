from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re
import shutil


TARGET = Path("/home/shineyang/.npm-global/lib/node_modules/openclaw/dist/auth-profiles-B5ypC5S-.js")


def main() -> None:
    text = TARGET.read_text(encoding="utf-8")
    original = text

    replacements = [
        (
            "\n\t\t});\n\t\t}\n\t\t} catch (err) {",
            "\n\t\t}\n\t\t} catch (err) {",
        ),
    ]

    for old, new in replacements:
        text = text.replace(old, new)

    if text == original:
        text, count = re.subn(
            r"\n([ \t]*)\}\);\n([ \t]*)\}\n([ \t]*)\} catch \(err\) \{",
            lambda m: f"\n{m.group(2)}}}\n{m.group(3)}}} catch (err) {{",
            text,
            count=1,
        )
        if count == 0:
            raise RuntimeError("no malformed tail found")

    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = Path("/home/shineyang/.openclaw/config-backups/runtime-patches")
    backup_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(TARGET, backup_dir / f"{TARGET.name}.before-fix-direct-tail-{stamp}.bak")
    TARGET.write_text(text, encoding="utf-8")
    print(stamp)


if __name__ == "__main__":
    main()
