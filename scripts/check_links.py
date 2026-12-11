#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Offline Markdown link and fragment checker (in-house zero-dependency linkcheck)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {".git", ".venv", "bin", "obj", "artifacts", "site", "node_modules", "conformance"}
FENCED_RE = re.compile(r"(?ms)^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING_RE = re.compile(r"(?m)^#{1,6}\s+(.+?)\s*$")


def slugify(heading: str) -> str:
    clean = re.sub(r"`([^`]*)`", r"\1", heading)
    clean = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", clean)
    clean = re.sub(r"[^\w\s-]", "", clean.lower()).strip()
    return re.sub(r"[\s]+", "-", clean)


def anchors_for(path: Path, cache: dict[Path, set[str]]) -> set[str]:
    if path not in cache:
        text = FENCED_RE.sub("", path.read_text(encoding="utf-8", errors="replace"))
        cache[path] = {slugify(h) for h in HEADING_RE.findall(text)}
    return cache[path]


def markdown_files() -> list[Path]:
    return sorted(
        path for path in ROOT.rglob("*.md")
        if not SKIP_PARTS.intersection(path.relative_to(ROOT).parts)
    )


def main() -> int:
    errors: list[str] = []
    anchor_cache: dict[Path, set[str]] = {}
    checked = 0

    for md in markdown_files():
        text = FENCED_RE.sub("", md.read_text(encoding="utf-8"))
        for raw_target in LINK_RE.findall(text):
            target = raw_target.strip("<>")
            if not target or target.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            checked += 1
            if target.startswith("#"):
                frag = target[1:]
                if frag and frag not in anchors_for(md, anchor_cache):
                    errors.append(f"{md.relative_to(ROOT)}: missing local anchor #{frag}")
                continue
            rel_part, _, frag = target.partition("#")
            resolved = (md.parent / rel_part).resolve()
            if not resolved.exists():
                # MkDocsgenerated docs/api/index.md is created at docs build time.
                if rel_part.endswith("api/index.md"):
                    continue
                errors.append(f"{md.relative_to(ROOT)}: broken relative link {target!r}")
                continue
            if frag and resolved.is_file() and resolved.suffix.lower() == ".md":
                if frag not in anchors_for(resolved, anchor_cache):
                    errors.append(f"{md.relative_to(ROOT)}: missing anchor #{frag} in {rel_part}")

    for err in errors:
        print(f"linkcheck: {err}", file=sys.stderr)
    if errors:
        return 1
    print(f"linkcheck: verified {checked} relative links and anchors across Markdown docs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
