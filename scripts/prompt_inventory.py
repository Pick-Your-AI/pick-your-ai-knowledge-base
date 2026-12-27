#!/usr/bin/env python3
"""Verify tracked prompts under prompts/ against primary index rows in prompts/README.md.

Checks
  1. Uses `git ls-files -z -- prompts` on the checkout so exact tracked paths and
     exact filename case are enforced without picking up untracked local files.
  2. Classifies `prompts/README.md` as the index, every other tracked `.md` file
     under `prompts/` as a runnable prompt unless line 1 is
     `<!-- prompt-inventory: exclude -->`, and ignores non-Markdown files.
  3. Parses only primary index rows in the `## Available prompts` table (the link in
     the first cell) so contextual links in other cells, prose, or prompt bodies
     neither satisfy missing entries nor trigger duplicates.
  4. Reports distinct, location-specific findings for missing index entries, stale
     entries, duplicate primary entries, and excluded prompts that remain indexed.

Usage: python3 scripts/prompt_inventory.py [--root <path>]
Exit 0 = pass, 1 = findings or error.
"""
from __future__ import annotations

import argparse
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = "prompts/README.md"
EXCLUSION_MARKER = "<!-- prompt-inventory: exclude -->"

_ATX_HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})(?:\s+(.*?))?\s*$")
_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_SEPARATOR_CELL_RE = re.compile(r"^:?-+:?$")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_COMMENT_RE = re.compile(r"^\s{0,3}<!--")
# What may follow a link destination: an optional quoted or parenthesized title, then `)`.
_LINK_END_RE = re.compile(
    r"""(?:\s+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\)))?\s*\)"""
)


@dataclass(frozen=True)
class IndexRow:
    """A parsed primary row from the `## Available prompts` table."""

    target: str
    raw_target: str
    line: int
    cells: tuple[str, ...]


@dataclass(frozen=True)
class Finding:
    """A location-specific prompt inventory violation."""

    rule: str
    path: str
    line: int
    message: str

    def format(self) -> str:
        return f"ERROR {self.path}:{self.line}: [{self.rule}] {self.message}"


def tracked_prompt_paths(root: Path) -> list[str]:
    """Return sorted exact tracked paths under `prompts/` from Git."""
    proc = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--", "prompts"],
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"git ls-files failed ({proc.returncode}): {err}")
    entries = [p for p in proc.stdout.decode("utf-8", errors="surrogateescape").split("\x00") if p]
    return sorted(entries)


def is_excluded_prompt(text: str) -> bool:
    """Return True only when line 1 matches the exact scoped exclusion marker."""
    lines = text.splitlines()
    if not lines:
        return False
    return lines[0].lstrip("\ufeff").strip() == EXCLUSION_MARKER


def _split_table_row(line: str) -> list[str]:
    """Split a Markdown pipe-table row into stripped cells, respecting backticks and escapes."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith("\\|"):
        stripped = stripped[:-1]

    cells: list[str] = []
    buf: list[str] = []
    i = 0
    in_ticks = 0
    n = len(stripped)
    while i < n:
        ch = stripped[i]
        if ch == "\\" and i + 1 < n and in_ticks == 0:
            buf.append(stripped[i : i + 2])
            i += 2
            continue
        if ch == "`":
            j = i
            while j < n and stripped[j] == "`":
                j += 1
            tick_len = j - i
            if in_ticks == 0:
                in_ticks = tick_len
            elif in_ticks == tick_len:
                in_ticks = 0
            buf.append(stripped[i:j])
            i = j
            continue
        if ch == "|" and in_ticks == 0:
            cells.append("".join(buf).strip())
            buf.clear()
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def _is_separator_row(cells: list[str]) -> bool:
    return bool(cells) and all(bool(_SEPARATOR_CELL_RE.fullmatch(c)) for c in cells)


def _skip_code_span(text: str, start: int) -> int:
    n = len(text)
    j = start
    while j < n and text[j] == "`":
        j += 1
    tick = text[start:j]
    close = text.find(tick, j)
    if close == -1:
        return j
    return close + len(tick)


def _extract_inline_links(cell: str) -> list[str]:
    """Extract raw inline link destinations `[label](target)` from a Markdown table cell."""
    targets: list[str] = []
    i = 0
    n = len(cell)
    while i < n:
        ch = cell[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "`":
            i = _skip_code_span(cell, i)
            continue
        if cell.startswith("<!--", i):
            end_comment = cell.find("-->", i + 4)
            if end_comment != -1:
                i = end_comment + 3
                continue
        if ch == "!" and i + 1 < n and cell[i + 1] == "[":
            i += 2
            continue
        if ch == "[":
            k = i + 1
            depth = 1
            while k < n and depth > 0:
                if cell[k] == "\\" and k + 1 < n:
                    k += 2
                    continue
                if cell[k] == "`":
                    k = _skip_code_span(cell, k)
                    continue
                if cell.startswith("<!--", k):
                    end_comment = cell.find("-->", k + 4)
                    if end_comment != -1:
                        k = end_comment + 3
                        continue
                if cell[k] == "[":
                    depth += 1
                elif cell[k] == "]":
                    depth -= 1
                k += 1
            if depth == 0 and k < n and cell[k] == "(":
                pos = k + 1
                while pos < n and cell[pos].isspace():
                    pos += 1
                if pos < n and cell[pos] == "<":
                    end_angle = cell.find(">", pos + 1)
                    if end_angle != -1:
                        raw = cell[pos + 1 : end_angle].strip()
                        link_end = _LINK_END_RE.match(cell, end_angle + 1)
                        if link_end:
                            targets.append(raw)
                            i = link_end.end()
                            continue
                else:
                    dest_start = pos
                    paren_depth = 0
                    while pos < n:
                        c = cell[pos]
                        if c == "\\" and pos + 1 < n:
                            pos += 2
                            continue
                        if c == "(":
                            paren_depth += 1
                        elif c == ")":
                            if paren_depth == 0:
                                break
                            paren_depth -= 1
                        elif c.isspace() and paren_depth == 0:
                            break
                        pos += 1
                    raw = cell[dest_start:pos].strip()
                    link_end = _LINK_END_RE.match(cell, pos)
                    if link_end:
                        targets.append(raw)
                        i = link_end.end()
                        continue
        i += 1
    return targets


def _normalize_prompt_target(raw_target: str) -> str | None:
    """Normalize a primary index link to `prompts/<rel>` without folding case."""
    target = raw_target.strip()
    if not target or "\\" in target or target.startswith(("/", "#")):
        return None
    if _SCHEME_RE.match(target):
        return None
    if "#" in target or "?" in target:
        return None
    while target.startswith("./"):
        target = target[2:]
    if not target:
        return None
    parts = PurePosixPath(target).parts
    if not parts or parts == (".",) or ".." in parts:
        return None
    return f"prompts/{target}"


def parse_available_prompts_table(readme_text: str) -> tuple[list[IndexRow], list[Finding]]:
    """Parse primary index rows under `## Available prompts` in `prompts/README.md`."""
    rows: list[IndexRow] = []
    findings: list[Finding] = []
    lines = readme_text.splitlines()

    found_section = False
    in_section = False
    fence_char = ""
    fence_len = 0
    table_header_seen = False
    table_header_arity = 0
    table_body_started = False
    in_comment = False

    for line_no, line in enumerate(lines, 1):
        if not fence_char and (in_comment or _COMMENT_RE.match(line)):
            in_comment = "-->" not in line
            line = ""

        fence_match = _FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)
            if not fence_char:
                fence_char = marker[0]
                fence_len = len(marker)
                continue
            if marker[0] == fence_char and len(marker) >= fence_len and line.strip() == marker:
                fence_char = ""
                fence_len = 0
                continue
        if fence_char:
            continue

        heading_match = _ATX_HEADING_RE.match(line)
        if heading_match:
            level = len(heading_match.group(1))
            title = (heading_match.group(2) or "").rstrip("#").strip()
            if level == 2 and title.casefold() == "available prompts":
                found_section = True
                in_section = True
                table_header_seen = False
                table_header_arity = 0
                table_body_started = False
                continue
            if in_section:
                in_section = False
                table_header_seen = False
                table_header_arity = 0
                table_body_started = False
            continue

        if not in_section:
            continue

        stripped = line.strip()
        if "|" not in stripped:
            table_header_seen = False
            table_header_arity = 0
            table_body_started = False
            continue

        cells = _split_table_row(stripped)
        if not table_body_started:
            if table_header_seen and len(cells) == table_header_arity and _is_separator_row(cells):
                table_body_started = True
            else:
                table_header_seen = True
                table_header_arity = len(cells)
            continue

        links = _extract_inline_links(cells[0])
        if len(links) == 0:
            findings.append(
                Finding(
                    "invalid-index-row",
                    INDEX_PATH,
                    line_no,
                    "primary index row first cell must link to a tracked prompt",
                )
            )
            continue
        if len(links) > 1:
            findings.append(
                Finding(
                    "invalid-index-row",
                    INDEX_PATH,
                    line_no,
                    "primary index row first cell must contain only one prompt link",
                )
            )
            continue

        raw_target = links[0]
        normalized = _normalize_prompt_target(raw_target)
        if normalized is None:
            findings.append(
                Finding(
                    "invalid-index-target",
                    INDEX_PATH,
                    line_no,
                    f"primary index target {raw_target!r} must be a relative path under prompts/",
                )
            )
            continue

        rows.append(
            IndexRow(
                target=normalized,
                raw_target=raw_target,
                line=line_no,
                cells=tuple(cells),
            )
        )

    if not found_section:
        findings.append(
            Finding(
                "missing-index-section",
                INDEX_PATH,
                1,
                'missing "## Available prompts" section',
            )
        )
    return rows, findings


def check_prompt_inventory(
    tracked_paths: Iterable[str],
    read_text: Callable[[str], str],
) -> tuple[list[IndexRow], list[Finding], dict[str, int]]:
    """Verify two-way consistency between tracked `prompts/**/*.md` and `prompts/README.md`."""
    tracked = sorted(set(tracked_paths))
    tracked_set = set(tracked)
    findings: list[Finding] = []

    if INDEX_PATH not in tracked_set:
        findings.append(
            Finding("missing-index", INDEX_PATH, 1, f"missing tracked index file {INDEX_PATH}")
        )
        return [], findings, {"runnable": 0, "excluded": 0, "indexed": 0}

    runnable: set[str] = set()
    excluded: set[str] = set()
    for path in tracked:
        if path == INDEX_PATH or not path.startswith("prompts/") or not path.lower().endswith(".md"):
            continue
        try:
            text = read_text(path)
        except (OSError, UnicodeDecodeError) as exc:
            findings.append(Finding("unreadable-prompt", path, 1, f"cannot read prompt: {exc}"))
            continue
        if is_excluded_prompt(text):
            excluded.add(path)
        else:
            runnable.add(path)

    try:
        readme_text = read_text(INDEX_PATH)
    except (OSError, UnicodeDecodeError) as exc:
        findings.append(Finding("unreadable-index", INDEX_PATH, 1, f"cannot read index: {exc}"))
        return [], findings, {"runnable": len(runnable), "excluded": len(excluded), "indexed": 0}

    rows, parse_findings = parse_available_prompts_table(readme_text)
    findings.extend(parse_findings)

    first_seen: dict[str, int] = {}
    indexed_targets: set[str] = set()
    for row in rows:
        if row.target in first_seen:
            findings.append(
                Finding(
                    "duplicate-index-entry",
                    INDEX_PATH,
                    row.line,
                    f"duplicate primary index entry for {row.target} (first indexed at line {first_seen[row.target]})",
                )
            )
            continue
        first_seen[row.target] = row.line
        indexed_targets.add(row.target)
        if row.target in excluded:
            findings.append(
                Finding(
                    "excluded-but-indexed",
                    INDEX_PATH,
                    row.line,
                    f"index entry points to excluded prompt {row.target}",
                )
            )
        elif row.target not in runnable:
            findings.append(
                Finding(
                    "stale-index-entry",
                    INDEX_PATH,
                    row.line,
                    f"index entry points to untracked path {row.target}",
                )
            )

    for path in sorted(runnable):
        if path not in indexed_targets:
            findings.append(
                Finding(
                    "missing-index-entry",
                    path,
                    1,
                    f"no primary index entry in {INDEX_PATH}",
                )
            )

    stats = {"runnable": len(runnable), "excluded": len(excluded), "indexed": len(rows)}
    return rows, findings, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        tracked = tracked_prompt_paths(root)
    except RuntimeError as exc:
        print(f"ERROR {INDEX_PATH}:1: [git-inventory] {exc}")
        print("FAIL")
        return 1

    _, findings, stats = check_prompt_inventory(
        tracked,
        lambda rel: (root / rel).read_text(encoding="utf-8"),
    )
    print(
        f"prompts: {stats['runnable']}  excluded: {stats['excluded']}  "
        f"indexed: {stats['indexed']}  findings: {len(findings)}"
    )
    for finding in findings:
        print(finding.format())
    print("FAIL" if findings else "PASS")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
