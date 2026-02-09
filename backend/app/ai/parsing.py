from __future__ import annotations

import re


_H2 = re.compile(r"^##\s+([A-Za-z0-9_-]+)\s*$", re.MULTILINE)


def split_sections(markdown: str) -> dict[str, str]:
    """
    Very small parser: splits `## SectionName` blocks into a dict.
    Returns lowercased keys.
    """
    matches = list(_H2.finditer(markdown))
    if not matches:
        return {"raw": markdown.strip()}

    out: dict[str, str] = {}
    for i, m in enumerate(matches):
        key = m.group(1).strip().lower()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(markdown)
        out[key] = markdown[start:end].strip()
    out["raw"] = markdown.strip()
    return out

