#!/usr/bin/env python3
"""Validate local Markdown destinations, anchors, images, and script references.

Checks Markdown files against the repository's tracked file tree (case-sensitive
even on case-insensitive filesystems). External URLs and non-resolvable
placeholders/cross-repo references are classified as ``unverified`` without
performing network requests; unparseable syntax is reported as ``unsupported``;
missing local paths, case mismatches, missing anchors, and missing/renamed
repo-local script paths are reported as ``broken`` (exit 1). A new file counts
once it is staged.

Default scope covers the pilot documentation surface: ``README.md``,
``prompts/**/*.md``, and any tracked Markdown document that links into
``prompts/``. Pass ``--all`` or explicit paths to widen or target the scan.

Usage:
    python3 scripts/markdown_links.py [--root PATH] [--all] [PATH ...]
"""

from __future__ import annotations

import argparse
import json
import posixpath
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

SCRIPT_EXTENSIONS = (".py", ".sh", ".js", ".ts", ".ps1")
LOCAL_SCRIPT_ROOTS = ("scripts/", "prompts/", "assets/", "tests/", "documents/build/")
SHELL_FENCE_LANGUAGES = {"", "sh", "bash", "zsh", "shell", "console", "python", "py"}

SCHEME_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.-]*):(.*)$")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ATX_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})(?:\s+(.*?))?(?:\s+#+)?\s*$")
SETEXT_RE = re.compile(r"^ {0,3}(=+|-+)\s*$")
LIST_MARKER_RE = re.compile(r"^( *)([-*+]|\d{1,9}[.)])(?:[ \t]+|$)")
BLOCK_INTERRUPTION_RE = re.compile(
    r"^ {0,3}(?:#{1,6}(?:[ \t]|$)|>|(?:[-*_][ \t]*){3,}$|```|~~~)"
)
# A line that starts a new list item, heading, table row or rule, also inside a quote.
BLOCK_START_RE = re.compile(
    r"^[ \t>]*(?:(?:[-*+]|\d{1,9}[.)])(?:[ \t]|$)|#{1,6}(?:[ \t]|$)|\||(?:=+|(?:[-*_][ \t]*){3,})$)"
)
REF_DEF_ONE_LINE_RE = re.compile(
    r'^ {0,3}\[(?!\^)([^\]]+)\]:[ \t]*(?:<([^>\n]+)>|([^\s]+))(?:\s+(?:"[^"]*"|\'[^\']*\'|\([^)]*\)))?\s*$'
)
REF_DEF_HEADER_RE = re.compile(r"^ {0,3}\[(?!\^)([^\]]+)\]:[ \t]*$")
REF_DEF_DEST_RE = re.compile(
    r'^[ \t]*(?:<([^>\n]+)>|([^\s]+))(?:\s+(?:"[^"]*"|\'[^\']*\'|\([^)]*\)))?\s*$'
)
HTML_TAG_START_RE = re.compile(r"<([a-zA-Z][a-zA-Z0-9-]*)(?=[\s/>])")
HTML_ATTR_RE = re.compile(
    r"""[\s/]*([^\s"'<>/=]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?"""
)
HTML_TAG_END_RE = re.compile(r"[\s/]*>")
AUTOLINK_RE = re.compile(r"<([a-zA-Z][a-zA-Z0-9+.-]*:[^>\s]+)>")
INLINE_LINK_START_RE = re.compile(r"(!?)\[")
REF_LINK_FULL_RE = re.compile(r"(!?)\[([^\]]+)\]\[([^\]]*)\]")
REF_LINK_SHORTCUT_RE = re.compile(r"(!?)\[([^\[\]]+)\](?!\s*[\[(])")
INLINE_CODE_RE = re.compile(r"(`+)([\s\S]*?)\1")
# Inline code or an HTML comment, whichever starts first on the line.
CODE_OR_COMMENT_RE = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)|<!--.*?(-->|$)")
ESCAPED_PUNCTUATION_RE = re.compile(r"\\([!-/:-@\[-`{-~])")
SCRIPT_TOKEN_RE = re.compile(
    r"""(?:^|[\s"'(=:])([A-Za-z0-9_./<>*{}$-]+\.(?:py|sh|js|ts|ps1)(?::L?\d+(?:-L?\d+)?)?)(?=$|[\s"'`),;:])"""
)
RUNNER_LINE_RE = re.compile(
    r"(?:^|\s|&&|\|\||;)(?:python3?|bash|sh|zsh|node|pwsh|env\s+\S+)\b"
)


@dataclass(frozen=True)
class Finding:
    """Single link, anchor, image, or script-reference diagnostic."""

    status: str  # "broken", "unverified", or "unsupported"
    file: str
    line: int
    target: str
    rule: str
    message: str
    repair: str = ""
    kind: str = "link"


@dataclass
class ValidationReport:
    """Result of validating a repository or target file set."""

    checked_files: list[str]
    verified_count: int
    findings: list[Finding]

    @property
    def broken(self) -> list[Finding]:
        return [f for f in self.findings if f.status == "broken"]

    @property
    def unverified(self) -> list[Finding]:
        return [f for f in self.findings if f.status == "unverified"]

    @property
    def unsupported(self) -> list[Finding]:
        return [f for f in self.findings if f.status == "unsupported"]

    @property
    def exit_code(self) -> int:
        return 1 if self.broken else 0


@dataclass(frozen=True)
class RepoTree:
    """Case-sensitive view of files and directories in the repository."""

    files: frozenset[str]
    dirs: frozenset[str]
    case_map: dict[str, list[str]]
    scripts_by_name: dict[str, list[str]]
    scripts_by_name_lower: dict[str, list[str]]


def _leading_cols(line: str) -> tuple[int, int]:
    cols = 0
    idx = 0
    while idx < len(line):
        ch = line[idx]
        if ch == " ":
            cols += 1
        elif ch == "\t":
            cols += 4 - (cols % 4)
        else:
            break
        idx += 1
    return cols, idx


def _git_ls_files_z(root: Path, *extra_args: str) -> tuple[bool, set[str]]:
    res = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", *extra_args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="surrogateescape",
    )
    if res.returncode != 0:
        return False, set()
    return True, {p for p in res.stdout.split("\0") if p}


def collect_tree(root: Path) -> RepoTree:
    """Enumerate files case-sensitively: the tracked ones when git is available, else the filesystem."""
    files: set[str] = set()
    git_dir = root / ".git"
    used_git = False
    if git_dir.exists():
        ok, tracked = _git_ls_files_z(root)
        if ok:
            used_git = True
            _, deleted = _git_ls_files_z(root, "--deleted")
            for rel in tracked - deleted:
                rel_posix = PurePosixPath(rel).as_posix()
                if (root / rel_posix).is_file():
                    files.add(rel_posix)

    if not used_git:
        for path in root.rglob("*"):
            if path.is_file():
                rel = path.relative_to(root).as_posix()
                if not rel.startswith(".git/"):
                    files.add(rel)

    # A symlink counts only if it leads to another listed file, so nothing outside the checkout is read.
    real_root = root.resolve()
    real_files = {str(real_root / rel) for rel in files}
    files = {rel for rel in files if str((root / rel).resolve()) in real_files}

    dirs: set[str] = set()
    case_map: dict[str, list[str]] = defaultdict(list)
    scripts_by_name: dict[str, list[str]] = defaultdict(list)
    scripts_by_name_lower: dict[str, list[str]] = defaultdict(list)

    for rel in sorted(files):
        case_map[rel.lower()].append(rel)
        parts = rel.split("/")
        for i in range(1, len(parts)):
            dirs.add("/".join(parts[:i]))
        if rel.endswith(SCRIPT_EXTENSIONS):
            name = parts[-1]
            scripts_by_name[name].append(rel)
            scripts_by_name_lower[name.lower()].append(rel)

    for d in sorted(dirs):
        case_map[d.lower()].append(d)

    return RepoTree(
        files=frozenset(files),
        dirs=frozenset(dirs),
        case_map=dict(case_map),
        scripts_by_name=dict(scripts_by_name),
        scripts_by_name_lower=dict(scripts_by_name_lower),
    )


def _strip_html_comments(line: str) -> tuple[str, bool]:
    """Drop ``<!-- ... -->`` outside inline code. The flag says a comment is still open at the end."""
    is_open = False

    def _replace(m: re.Match[str]) -> str:
        nonlocal is_open
        if m.group(1):
            return m.group(0)
        is_open = not m.group(2)
        return ""

    return CODE_OR_COMMENT_RE.sub(_replace, line), is_open


def iter_prose_and_code(
    text: str,
) -> tuple[list[tuple[int, str]], list[tuple[int, str, str]]]:
    """Split Markdown lines into (prose_lines, fenced_code_lines).

    Both fenced and 4-space/tab indented code blocks are excluded from prose_lines,
    and HTML comments are stripped. fenced_code_lines collects ``(lineno, lang, line)``
    for shell/script analysis.
    """
    prose: list[tuple[int, str]] = []
    fenced: list[tuple[int, str, str]] = []

    fence_char = ""
    fence_len = 0
    fence_lang = ""
    fence_base = 0  # indentation of the list item that holds the fence
    can_start_indented = True
    in_indented = False
    list_stack: list[int] = []
    in_paragraph = False
    comment = ""  # "block" or "inline" while inside an open comment

    for lineno, line in enumerate(text.splitlines(), 1):
        if comment == "inline" and not line.strip():
            comment = ""  # a comment in running text cannot outlive its paragraph
        if comment:
            _, closed, line = line.partition("-->")
            comment = "" if closed else comment
        cols, idx = _leading_cols(line)
        if fence_char and line.strip() and cols < fence_base:
            fence_char = ""  # the list item ended, and its fence with it
        if fence_char:
            m_close = re.match(rf"{re.escape(fence_char)}{{{fence_len},}}\s*$", line[idx:])
            if m_close and cols < fence_base + 4:
                fence_char = ""
                fence_len = 0
                fence_lang = ""
                can_start_indented = True
                in_paragraph = False
                continue
            fenced.append((lineno, fence_lang, line))
            continue

        stripped = line.strip()
        if not stripped:
            can_start_indented = True
            in_indented = False
            in_paragraph = False
            continue

        active_indent = list_stack[-1] if list_stack else None

        if in_indented and cols >= 4:
            fenced.append((lineno, "indented", line))
            continue
        in_indented = False

        if can_start_indented and active_indent is None and cols >= 4:
            in_indented = True
            in_paragraph = False
            fenced.append((lineno, "indented", line))
            continue

        if active_indent is not None and cols >= active_indent + 4 and can_start_indented:
            in_indented = True
            in_paragraph = False
            fenced.append((lineno, "indented", line))
            continue

        m_list = LIST_MARKER_RE.match(line)
        if m_list:
            indent = len(m_list.group(1))
            while list_stack and list_stack[-1] > indent:
                list_stack.pop()
            active_indent = cols = idx = len(m_list.group(0))
            list_stack.append(active_indent)

        m_fence = FENCE_RE.match(line[idx:]) if cols < (active_indent or 0) + 4 else None
        if m_fence:
            marker, info = m_fence.group(1), m_fence.group(2).strip()
            if marker[0] == "`" and "`" in info:
                pass
            else:
                fence_char = marker[0]
                fence_len = len(marker)
                fence_lang = info.split()[0].lower() if info else ""
                can_start_indented = False
                in_paragraph = False
                while list_stack and cols < list_stack[-1]:
                    list_stack.pop()
                fence_base = list_stack[-1] if list_stack else 0
                continue

        line, is_open = _strip_html_comments(line)
        comment = ("inline" if line.strip() else "block") if is_open else ""
        if not line.strip():
            can_start_indented = True
            in_paragraph = False
            continue

        if m_list:
            can_start_indented = False
            in_paragraph = True
            prose.append((lineno, line))
            continue

        if list_stack and cols < list_stack[-1]:
            if not in_paragraph or BLOCK_INTERRUPTION_RE.match(line):
                while list_stack and cols < list_stack[-1]:
                    list_stack.pop()

        is_heading = bool(ATX_HEADING_RE.match(line))
        can_start_indented = is_heading
        in_paragraph = not is_heading
        prose.append((lineno, line))

    return prose, fenced


def strip_inline_code_spans(prose_lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Replace inline code spans (including multiline spans in a paragraph) with spaces."""
    if not prose_lines:
        return []

    def _flush(buf: list[tuple[int, str]]) -> list[tuple[int, str]]:
        if not buf:
            return []
        joined = "\n".join(text for _, text in buf)
        out_chars: list[str] = []
        i = 0
        n = len(joined)
        while i < n:
            if joined[i] == "`":
                run_end = i
                while run_end < n and joined[run_end] == "`":
                    run_end += 1
                tick_len = run_end - i
                # Find matching closing backtick run of exact length.
                pos = run_end
                close_start = -1
                while pos < n:
                    idx = joined.find("`", pos)
                    if idx == -1:
                        break
                    cend = idx
                    while cend < n and joined[cend] == "`":
                        cend += 1
                    if cend - idx == tick_len:
                        close_start = idx
                        close_end = cend
                        break
                    pos = cend
                if close_start != -1:
                    for ch in joined[i:close_end]:
                        out_chars.append("\n" if ch == "\n" else " ")
                    i = close_end
                    continue
                out_chars.append(joined[i:run_end])
                i = run_end
                continue
            out_chars.append(joined[i])
            i += 1
        stripped_lines = "".join(out_chars).split("\n")
        return [(buf[idx][0], stripped_lines[idx]) for idx in range(len(buf))]

    result: list[tuple[int, str]] = []
    paragraph: list[tuple[int, str]] = []
    prev_lineno = -1

    for lineno, line in prose_lines:
        if (
            paragraph
            and (
                lineno != prev_lineno + 1
                or BLOCK_INTERRUPTION_RE.match(line)
                or LIST_MARKER_RE.match(line)
                or SETEXT_RE.match(line)
                or REF_DEF_HEADER_RE.match(line)
                or REF_DEF_ONE_LINE_RE.match(line)
            )
        ):
            result.extend(_flush(paragraph))
            paragraph = []
        paragraph.append((lineno, line))
        prev_lineno = lineno
        if ATX_HEADING_RE.match(line):
            result.extend(_flush(paragraph))
            paragraph = []

    result.extend(_flush(paragraph))
    return result


def _clean_heading_text(raw: str) -> str:
    code = iter([m.group(2) for m in INLINE_CODE_RE.finditer(raw)])
    text = INLINE_CODE_RE.sub("\0", raw)  # inline code keeps its text as written, put back below
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"(?<!\w)__([^\n]+?)__(?!\w)", r"\1", text)
    text = re.sub(r"(?<!\w)_([^_\n]+?)_(?!\w)", r"\1", text)
    text = re.sub(r"(\*\*|\*|~~)", "", text)
    return re.sub("\0", lambda _: next(code, ""), text).strip()


def github_heading_slug(raw_heading: str) -> str:
    """Compute GitHub's base heading slug (lowercase, remove punctuation except '-' and '_', space -> '-')."""
    cleaned = _clean_heading_text(raw_heading).lower()
    cleaned = re.sub(r"[^\w\s-]", "", cleaned)
    return cleaned.replace(" ", "-")


def extract_anchors(text: str) -> set[str]:
    """Extract GitHub-style heading anchors (with -1, -2 suffixes) and explicit HTML id/name anchors."""
    prose, _ = iter_prose_and_code(text)
    anchors: set[str] = set()
    heading_counts: Counter[str] = Counter()

    def _add_heading(raw: str) -> None:
        base = github_heading_slug(raw)
        if not base:
            return
        idx = heading_counts[base]
        heading_counts[base] += 1
        candidate = base if idx == 0 else f"{base}-{idx}"
        while candidate in anchors:
            idx = heading_counts[base]
            heading_counts[base] += 1
            candidate = f"{base}-{idx}"
        anchors.add(candidate)

    for idx, (lineno, line) in enumerate(prose):
        m_atx = ATX_HEADING_RE.match(line)
        if m_atx:
            _add_heading(m_atx.group(2) or "")
        elif (
            idx + 1 < len(prose)
            and prose[idx + 1][0] == lineno + 1
            and SETEXT_RE.match(prose[idx + 1][1])
            and not BLOCK_INTERRUPTION_RE.match(line)
            and not LIST_MARKER_RE.match(line)
            and not REF_DEF_HEADER_RE.match(line)
            and not REF_DEF_ONE_LINE_RE.match(line)
        ):
            _add_heading(line)

    for chunk in _iter_prose_chunks(strip_inline_code_spans(prose), set()):
        for _, _, attrs in _iter_html_tags("\n".join(line for _, line in chunk)):
            anchors.update(attrs[key] for key in ("id", "name") if attrs.get(key))

    return anchors


def _iter_html_tags(text: str) -> list[tuple[str, int, dict[str, str]]]:
    """Return ``(tag, offset, attributes)`` for every HTML start tag, including tags that wrap across lines."""
    found: list[tuple[str, int, dict[str, str]]] = []
    for m_tag in HTML_TAG_START_RE.finditer(text):
        attrs: dict[str, str] = {}
        pos = m_tag.end()
        while m_attr := HTML_ATTR_RE.match(text, pos):
            attrs.setdefault(m_attr.group(1).lower(), m_attr.group(2) or m_attr.group(3) or m_attr.group(4) or "")
            pos = m_attr.end()
        if HTML_TAG_END_RE.match(text, pos):
            found.append((m_tag.group(1).lower(), m_tag.start(), attrs))
    return found


def _unescape(dest: str) -> str:
    """Resolve Markdown backslash escapes, so ``guide\\(1\\).md`` names ``guide(1).md``."""
    return ESCAPED_PUNCTUATION_RE.sub(r"\1", dest)


def _norm_label(label: str) -> str:
    return re.sub(r"\s+", " ", label.strip()).lower()


def extract_reference_definitions(
    stripped_prose: list[tuple[int, str]],
) -> tuple[dict[str, tuple[str, int]], set[int]]:
    """Extract reference-style link definitions (single-line and multiline)."""
    defs: dict[str, tuple[str, int]] = {}
    def_lines: set[int] = set()
    i = 0
    n = len(stripped_prose)
    while i < n:
        lineno, line = stripped_prose[i]
        m_one = REF_DEF_ONE_LINE_RE.match(line)
        if m_one:
            key = _norm_label(m_one.group(1))
            dest = (m_one.group(2) or m_one.group(3) or "").strip()
            if key and key not in defs:
                defs[key] = (_unescape(dest), lineno)
            def_lines.add(lineno)
            i += 1
            continue

        m_head = REF_DEF_HEADER_RE.match(line)
        if m_head and i + 1 < n and stripped_prose[i + 1][0] == lineno + 1:
            next_lineno, next_line = stripped_prose[i + 1]
            m_dest = REF_DEF_DEST_RE.match(next_line)
            if m_dest:
                key = _norm_label(m_head.group(1))
                dest = (m_dest.group(1) or m_dest.group(2) or "").strip()
                if key and key not in defs:
                    defs[key] = (_unescape(dest), lineno)
                def_lines.add(lineno)
                def_lines.add(next_lineno)
                i += 2
                continue
        i += 1
    return defs, def_lines


def _iter_inline_links(line: str) -> list[tuple[str, str, str, int, int]]:
    """Parse ``[text](dest "title")`` and ``![alt](dest)`` supporting nested parens and ``<...>``."""
    found: list[tuple[str, str, str, int, int]] = []
    i = 0
    n = len(line)
    while i < n:
        m = INLINE_LINK_START_RE.search(line, i)
        if not m:
            break
        start = m.start()
        if start > 0 and line[start - 1] == "\\":
            i = m.end()
            continue
        bang = m.group(1)
        pos = m.end()
        depth = 1
        while pos < n and depth > 0:
            ch = line[pos]
            if ch == "\\" and pos + 1 < n:
                pos += 2
                continue
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
            pos += 1
        if depth != 0:
            i = m.end()
            continue
        label = line[m.end() : pos - 1]
        if pos >= n or line[pos] != "(":
            i = m.end()  # plain brackets or a reference link: look inside them too
            continue
        # Parse destination inside (...), allowing balanced parens or <...>.
        p = pos + 1
        while p < n and line[p] in " \t\r\n":
            p += 1
        if p >= n:
            break
        raw_dest = ""
        if line[p] == "<":
            end_angle = line.find(">", p + 1)
            if end_angle == -1:
                i = pos + 1
                continue
            raw_dest = line[p + 1 : end_angle].strip()
            q = end_angle + 1
            while q < n and line[q] != ")":
                q += 1
            if q >= n:
                i = pos + 1
                continue
            close_paren = q
        else:
            p_start = p
            paren_depth = 0
            dest_end = -1
            while p < n:
                ch = line[p]
                if ch == "\\" and p + 1 < n:
                    p += 2
                    continue
                if ch == "(":
                    paren_depth += 1
                elif ch == ")":
                    if paren_depth == 0:
                        dest_end = p
                        break
                    paren_depth -= 1
                elif ch in " \t\r\n" and paren_depth == 0:
                    dest_end = p
                    break
                p += 1
            if dest_end == -1:
                i = pos + 1
                continue
            raw_dest = line[p_start:dest_end].strip()
            q = dest_end
            if line[q] != ")":
                # Skip whitespace after destination; only quoted or parenthesized titles are valid.
                t = q
                while t < n and line[t] in " \t\r\n":
                    t += 1
                if t < n and line[t] == ")":
                    q = t
                elif t < n and line[t] in ('"', "'", "("):
                    delim = ")" if line[t] == "(" else line[t]
                    t += 1
                    while t < n:
                        if line[t] == "\\" and t + 1 < n:
                            t += 2
                            continue
                        if line[t] == delim:
                            t += 1
                            break
                        t += 1
                    else:
                        i = pos + 1
                        continue
                    while t < n and line[t] in " \t\r\n":
                        t += 1
                    if t >= n or line[t] != ")":
                        i = pos + 1
                        continue
                    q = t
                else:
                    # Unescaped whitespace inside destination (not a valid title): capture up to ')'.
                    u = q
                    u_depth = 0
                    while u < n:
                        ch = line[u]
                        if ch == "\\" and u + 1 < n:
                            u += 2
                            continue
                        if ch == "(":
                            u_depth += 1
                        elif ch == ")":
                            if u_depth == 0:
                                break
                            u_depth -= 1
                        u += 1
                    if u >= n:
                        i = pos + 1
                        continue
                    raw_dest = line[p_start:u].strip()
                    q = u
            close_paren = q

        kind = "image" if bang else "link"
        found.append((kind, label, _unescape(raw_dest), start, close_paren + 1))
        if not bang:  # a label can hold images: [![alt](src)](dest)
            found.extend(
                (k, text, dest, m.end() + s, m.end() + e) for k, text, dest, s, e in _iter_inline_links(label)
            )
        i = close_paren + 1
    return found


def _normalize_repo_path(referrer: str, raw_path: str) -> tuple[str | None, bool]:
    """Resolve raw_path relative to referrer or repo root.

    Returns ``(normalized_posix_path, escaped_root)``.
    """
    decoded = unquote(raw_path)
    if decoded.startswith("/"):
        joined = decoded.lstrip("/")
    else:
        base_dir = PurePosixPath(referrer).parent.as_posix()
        joined = decoded if base_dir == "." else f"{base_dir}/{decoded}"
    norm = posixpath.normpath(joined)
    if norm == ".":
        return "", False
    if norm == ".." or norm.startswith("../"):
        return None, True
    return norm, False


def _suggest_case_repair(target: str, tree: RepoTree) -> str:
    matches = tree.case_map.get(target.lower(), [])
    if len(matches) == 1:
        return f"use exact path `{matches[0]}`"
    if matches:
        return f"check exact casing; candidates: {', '.join(matches)}"
    return ""


def _resolve_local_target(
    *,
    root: Path,
    referrer: str,
    lineno: int,
    raw_target: str,
    kind: str,
    tree: RepoTree,
    anchor_cache: dict[str, set[str]],
) -> tuple[Finding | None, bool]:
    """Validate one link/image destination. Returns ``(finding_or_none, verified_bool)``."""
    target = raw_target.strip()
    if not target:
        return (
            Finding(
                status="unsupported",
                file=referrer,
                line=lineno,
                target=raw_target,
                rule="empty_destination",
                message="empty destination cannot be resolved",
                repair="provide a valid local path, fragment, or URL",
                kind=kind,
            ),
            False,
        )

    scheme_match = SCHEME_RE.match(target)
    if scheme_match:
        return (
            Finding(
                status="unverified",
                file=referrer,
                line=lineno,
                target=target,
                rule="external_scheme",
                message=f"external or non-local scheme '{scheme_match.group(1)}' not probed offline",
                kind=kind,
            ),
            False,
        )

    if target.startswith("//"):
        return (
            Finding(
                status="unverified",
                file=referrer,
                line=lineno,
                target=target,
                rule="protocol_relative_url",
                message="protocol-relative URL not probed offline",
                kind=kind,
            ),
            False,
        )

    if any(ch.isspace() for ch in target):
        return (
            Finding(
                status="unsupported",
                file=referrer,
                line=lineno,
                target=target,
                rule="whitespace_in_destination",
                message="destination contains unescaped whitespace",
                repair="percent-encode spaces or wrap the destination in angle brackets",
                kind=kind,
            ),
            False,
        )

    if "#" in target:
        path_and_query, fragment = target.split("#", 1)
    else:
        path_and_query, fragment = target, None
    path_part = path_and_query.split("?", 1)[0]

    if not path_part:
        target_path = referrer
        is_dir = False
    else:
        resolved, escaped = _normalize_repo_path(referrer, path_part)
        if escaped or resolved is None:
            return (
                Finding(
                    status="broken",
                    file=referrer,
                    line=lineno,
                    target=target,
                    rule="escapes_repository",
                    message="local path escapes repository root",
                    repair="point to a tracked file inside the repository",
                    kind=kind,
                ),
                False,
            )
        resolved_clean = resolved.rstrip("/")
        if resolved_clean in tree.files:
            target_path = resolved_clean
            is_dir = False
        elif resolved_clean in tree.dirs or resolved_clean == "":
            target_path = resolved_clean
            is_dir = True
        else:
            repair = _suggest_case_repair(resolved_clean, tree)
            rule = "case_mismatch" if repair else "missing_target"
            msg = (
                f"path case mismatch for '{resolved_clean}'"
                if repair
                else f"missing local target '{resolved_clean}'"
            )
            return (
                Finding(
                    status="broken",
                    file=referrer,
                    line=lineno,
                    target=target,
                    rule=rule,
                    message=msg,
                    repair=repair or "restore the file, `git add` it if it is new, or update the reference",
                    kind=kind,
                ),
                False,
            )

    if fragment:
        if is_dir:
            return (
                Finding(
                    status="broken",
                    file=referrer,
                    line=lineno,
                    target=target,
                    rule="fragment_on_directory",
                    message=f"directory target '{target_path or '.'}' cannot satisfy fragment '#{fragment}'",
                    repair="link directly to a Markdown file with that heading or remove the fragment",
                    kind=kind,
                ),
                False,
            )
        if not target_path.lower().endswith(".md"):
            return (
                Finding(
                    status="unsupported",
                    file=referrer,
                    line=lineno,
                    target=target,
                    rule="non_markdown_fragment",
                    message=f"fragment '#{fragment}' on non-Markdown file '{target_path}' is not checked",
                    kind=kind,
                ),
                False,
            )
        if target_path not in anchor_cache:
            content = (root / target_path).read_text(encoding="utf-8", errors="replace")
            anchor_cache[target_path] = extract_anchors(content)
        decoded_frag = unquote(fragment)
        anchors = anchor_cache[target_path]
        if fragment not in anchors and decoded_frag not in anchors:
            case_matches = [a for a in sorted(anchors) if a.lower() == decoded_frag.lower()]
            repair = (
                f"use exact anchor '#{case_matches[0]}'"
                if case_matches
                else f"update fragment or add heading/anchor '#{decoded_frag}' in {target_path}"
            )
            return (
                Finding(
                    status="broken",
                    file=referrer,
                    line=lineno,
                    target=target,
                    rule="missing_anchor",
                    message=f"anchor '#{fragment}' not found in '{target_path}'",
                    repair=repair,
                    kind=kind,
                ),
                False,
            )

    return None, True


def _is_placeholder_or_external_script(token: str) -> bool:
    if any(marker in token for marker in ("<", ">", "$", "{", "}", "*", "...")):
        return True
    if SCHEME_RE.match(token):
        return True
    if "/" in token and not token.startswith(("./", "../", *LOCAL_SCRIPT_ROOTS)):
        # Domain names or cross-repo examples like pick-your-ai-research/scripts/...
        first = token.split("/", 1)[0]
        if "." in first or first.startswith("pick-your-ai-") or "skill" in first:
            return True
    return False


def _extract_script_references(
    text: str,
    prose: list[tuple[int, str]],
    fenced: list[tuple[int, str, str]],
) -> list[tuple[int, str]]:
    """Extract literal script path/name references from inline code spans and shell blocks."""
    refs: list[tuple[int, str]] = []
    seen: set[tuple[int, str]] = set()

    def _scan_fragment(lineno: int, snippet: str, require_runner_for_bare: bool) -> None:
        has_runner = bool(RUNNER_LINE_RE.search(snippet))
        for m in SCRIPT_TOKEN_RE.finditer(snippet):
            token = m.group(1)
            if re.search(r":L?\d+(?:-L?\d+)?$", token):
                token = re.sub(r":L?\d+(?:-L?\d+)?$", "", token)
            if "/" not in token and require_runner_for_bare and not has_runner:
                continue
            key = (lineno, token)
            if key not in seen:
                seen.add(key)
                refs.append(key)

    # Scan inline code spans in prose lines (including multiline spans).
    joined = "\n".join(line for _, line in prose)
    line_starts: list[int] = []
    offset = 0
    for _, line in prose:
        line_starts.append(offset)
        offset += len(line) + 1
    for m in INLINE_CODE_RE.finditer(joined):
        pos = m.start()
        # Map character offset back to prose line number.
        idx = 0
        while idx + 1 < len(line_starts) and line_starts[idx + 1] <= pos:
            idx += 1
        lineno = prose[idx][0]
        _scan_fragment(lineno, m.group(2), require_runner_for_bare=False)

    # Scan shell/command lines inside fenced code blocks.
    for lineno, lang, line in fenced:
        if lang not in SHELL_FENCE_LANGUAGES:
            continue
        if RUNNER_LINE_RE.search(line) or any(prefix in line for prefix in LOCAL_SCRIPT_ROOTS):
            _scan_fragment(lineno, line, require_runner_for_bare=True)

    return refs


def _check_script_reference(
    referrer: str,
    lineno: int,
    token: str,
    tree: RepoTree,
) -> tuple[Finding | None, bool]:
    if _is_placeholder_or_external_script(token):
        return (
            Finding(
                status="unverified",
                file=referrer,
                line=lineno,
                target=token,
                rule="non_literal_script_ref",
                message=f"script reference '{token}' is a placeholder or external path",
                kind="script",
            ),
            False,
        )

    if "/" in token:
        if token.startswith(("./", "../")):
            resolved, escaped = _normalize_repo_path(referrer, token)
        else:
            resolved, escaped = posixpath.normpath(token.lstrip("/")), False
        if escaped or resolved is None:
            return (
                Finding(
                    status="broken",
                    file=referrer,
                    line=lineno,
                    target=token,
                    rule="escapes_repository",
                    message=f"script path '{token}' escapes repository root",
                    repair="reference a tracked script inside the repository",
                    kind="script",
                ),
                False,
            )
        if resolved in tree.files:
            return None, True
        repair = _suggest_case_repair(resolved, tree)
        if repair:
            return (
                Finding(
                    status="broken",
                    file=referrer,
                    line=lineno,
                    target=token,
                    rule="case_mismatch",
                    message=f"script path case mismatch for '{resolved}'",
                    repair=repair,
                    kind="script",
                ),
                False,
            )
        if referrer.startswith(("documents/", "_Documents2CodeAudit/", "_MeMyselfandI/")) and (
            not referrer.startswith("documents/build/")
            or referrer.startswith("documents/build/sources/")
        ):
            return (
                Finding(
                    status="unverified",
                    file=referrer,
                    line=lineno,
                    target=token,
                    rule="cross_repo_script_ref",
                    message=f"cross-repo script reference '{token}' from '{referrer}' cannot be verified in this repository",
                    kind="script",
                ),
                False,
            )
        if resolved.startswith(LOCAL_SCRIPT_ROOTS) or token.startswith(("./", "../")):
            return (
                Finding(
                    status="broken",
                    file=referrer,
                    line=lineno,
                    target=token,
                    rule="missing_script_path",
                    message=f"literal script path '{resolved}' does not exist in tracked tree",
                    repair="update the script reference to the current tracked path",
                    kind="script",
                ),
                False,
            )
        return (
            Finding(
                status="unverified",
                file=referrer,
                line=lineno,
                target=token,
                rule="untracked_script_path",
                message=f"script path '{resolved}' is not in this repository's tracked tree",
                kind="script",
            ),
            False,
        )

    # Bare script filename.
    ref_dir = PurePosixPath(referrer).parent.as_posix()
    local_candidate = token if ref_dir == "." else f"{ref_dir}/{token}"
    if local_candidate in tree.files:
        return None, True

    exact_matches = tree.scripts_by_name.get(token, [])
    if len(exact_matches) == 1:
        return None, True
    if len(exact_matches) > 1:
        return (
            Finding(
                status="unverified",
                file=referrer,
                line=lineno,
                target=token,
                rule="ambiguous_script_name",
                message=f"bare script name '{token}' matches multiple files: {', '.join(exact_matches)}",
                kind="script",
            ),
            False,
        )

    lower_matches = tree.scripts_by_name_lower.get(token.lower(), [])
    if lower_matches:
        return (
            Finding(
                status="broken",
                file=referrer,
                line=lineno,
                target=token,
                rule="case_mismatch",
                message=f"script name case mismatch for '{token}'",
                repair=f"use exact script name/path `{lower_matches[0]}`",
                kind="script",
            ),
            False,
        )

    return (
        Finding(
            status="unverified",
            file=referrer,
            line=lineno,
            target=token,
            rule="unmatched_script_name",
            message=f"bare script name '{token}' matches no tracked script in this repository",
            kind="script",
        ),
        False,
    )


def _iter_prose_chunks(
    stripped_prose: list[tuple[int, str]],
    def_lines: set[int],
) -> list[list[tuple[int, str]]]:
    """Group non-definition, non-blank prose lines into chunks of one paragraph, list item, heading or table row."""
    chunks: list[list[tuple[int, str]]] = []
    cur_chunk: list[tuple[int, str]] = []
    for lineno, line in stripped_prose:
        if lineno in def_lines or not line.strip():
            if cur_chunk:
                chunks.append(cur_chunk)
                cur_chunk = []
            continue
        if cur_chunk and (
            lineno != cur_chunk[-1][0] + 1
            or BLOCK_START_RE.match(line)
            or ATX_HEADING_RE.match(cur_chunk[-1][1])
        ):
            chunks.append(cur_chunk)
            cur_chunk = []
        cur_chunk.append((lineno, line))
    if cur_chunk:
        chunks.append(cur_chunk)
    return chunks


def validate_file(
    *,
    root: Path,
    rel_path: str,
    tree: RepoTree,
    anchor_cache: dict[str, set[str]],
) -> tuple[list[Finding], int]:
    """Validate all links, images, HTML destinations, and script refs in one Markdown file."""
    content = (root / rel_path).read_text(encoding="utf-8", errors="replace")
    prose, fenced = iter_prose_and_code(content)
    stripped_prose = strip_inline_code_spans(prose)
    ref_defs, def_lines = extract_reference_definitions(stripped_prose)

    findings: list[Finding] = []
    verified = 0
    used_ref_keys: set[str] = set()

    def _handle_target(lineno: int, raw_target: str, kind: str) -> None:
        nonlocal verified
        finding, is_verified = _resolve_local_target(
            root=root,
            referrer=rel_path,
            lineno=lineno,
            raw_target=raw_target,
            kind=kind,
            tree=tree,
            anchor_cache=anchor_cache,
        )
        if finding is not None:
            findings.append(finding)
        if is_verified:
            verified += 1

    inline_spans_by_line: dict[int, list[tuple[int, int]]] = defaultdict(list)
    # Scan inline links per contiguous non-blank prose chunk so hard-wrapped links are checked.
    chunks = _iter_prose_chunks(stripped_prose, def_lines)

    for chunk in chunks:
        line_ranges: list[tuple[int, int, int]] = []
        offset = 0
        for lineno, line in chunk:
            line_ranges.append((offset, offset + len(line), lineno))
            offset += len(line) + 1
        chunk_text = "\n".join(line for _, line in chunk)
        for kind, _, raw_dest, start, end in _iter_inline_links(chunk_text):
            link_lineno = chunk[0][0]
            for l_start, l_end, lineno in line_ranges:
                if l_start <= start <= l_end:
                    link_lineno = lineno
                ov_start = max(start, l_start) - l_start
                ov_end = min(end, l_end) - l_start
                if ov_start < ov_end:
                    inline_spans_by_line[lineno].append((ov_start, ov_end))
            _handle_target(link_lineno, raw_dest, kind)

        # HTML destinations: <img src>, <source srcset>, <a href>
        for tag, start, attrs in _iter_html_tags(chunk_text):
            tag_lineno = chunk[0][0] + chunk_text.count("\n", 0, start)
            if tag == "img" and "src" in attrs:
                _handle_target(tag_lineno, attrs["src"], "image")
            elif tag == "a" and "href" in attrs:
                _handle_target(tag_lineno, attrs["href"], "link")
            elif tag == "source":
                for candidate in attrs.get("srcset", "").split(","):
                    if candidate.strip():
                        _handle_target(tag_lineno, candidate.split()[0], "image")

    for lineno, line in stripped_prose:
        if lineno in def_lines:
            continue

        inline_spans = inline_spans_by_line.get(lineno, [])

        def _overlaps_inline(pos_start: int, pos_end: int) -> bool:
            return any(not (pos_end <= s or pos_start >= e) for s, e in inline_spans)

        # Full/collapsed reference links: [text][label] or [label][]
        ref_spans: list[tuple[int, int]] = list(inline_spans)
        for m in REF_LINK_FULL_RE.finditer(line):
            if _overlaps_inline(m.start(), m.end()):
                continue
            ref_spans.append((m.start(), m.end()))
            bang, text_part, label_part = m.group(1), m.group(2), m.group(3)
            key = _norm_label(label_part or text_part)
            if key in ref_defs:
                used_ref_keys.add(key)
                _handle_target(lineno, ref_defs[key][0], "image" if bang else "link")

        # Shortcut reference links: [label] (only checked if a matching definition exists).
        for m in REF_LINK_SHORTCUT_RE.finditer(line):
            if any(not (m.end() <= s or m.start() >= e) for s, e in ref_spans):
                continue
            bang, label_part = m.group(1), m.group(2)
            key = _norm_label(label_part)
            if key in ref_defs:
                used_ref_keys.add(key)
                _handle_target(lineno, ref_defs[key][0], "image" if bang else "link")

        # Autolinks <https://...>
        for m in AUTOLINK_RE.finditer(line):
            if any(not (m.end() <= s or m.start() >= e) for s, e in ref_spans):
                continue
            _handle_target(lineno, m.group(1), "autolink")

    # Unused reference definitions still validate their destination (unless dead? validate defined targets).
    for key, (dest, def_lineno) in ref_defs.items():
        if key not in used_ref_keys:
            _handle_target(def_lineno, dest, "reference_definition")

    # Script references inside code spans and shell fenced blocks.
    for lineno, token in _extract_script_references(content, prose, fenced):
        finding, is_verified = _check_script_reference(rel_path, lineno, token, tree)
        if finding is not None:
            findings.append(finding)
        if is_verified:
            verified += 1

    return findings, verified


def select_pilot_files(root: Path, tree: RepoTree) -> list[str]:
    """Select README.md, prompts/**/*.md, and any tracked Markdown linking into prompts/."""
    selected: set[str] = set()
    all_md = sorted(
        f for f in tree.files if f.endswith(".md") and not f.startswith("tests/fixtures/")
    )
    for md in all_md:
        if md == "README.md" or md.startswith("prompts/"):
            selected.add(md)
            continue
        content = (root / md).read_text(encoding="utf-8", errors="replace")
        if "prompts" in unquote(content):
            # Confirm an actual non-code link resolves into prompts/.
            prose, _ = iter_prose_and_code(content)
            stripped = strip_inline_code_spans(prose)
            defs, def_lines = extract_reference_definitions(stripped)
            candidates: list[str] = [dest for dest, _ in defs.values()]
            for chunk in _iter_prose_chunks(stripped, def_lines):
                chunk_text = "\n".join(line for _, line in chunk)
                candidates.extend(d for _, _, d, _, _ in _iter_inline_links(chunk_text))
                candidates.extend(a.get("href", "") for tag, _, a in _iter_html_tags(chunk_text) if tag == "a")
            for raw_dest in candidates:
                dest = raw_dest.split("#", 1)[0].split("?", 1)[0].strip()
                if not dest or SCHEME_RE.match(dest):
                    continue
                resolved, escaped = _normalize_repo_path(md, dest)
                if not escaped and resolved and (resolved == "prompts" or resolved.startswith("prompts/")):
                    selected.add(md)
                    break
    return sorted(selected)


def validate_markdown_links(
    root: Path | str = ROOT,
    *,
    paths: list[str] | None = None,
    include_all: bool = False,
) -> ValidationReport:
    """Validate Markdown links and script references under ``root``."""
    root_path = Path(root).resolve()
    tree = collect_tree(root_path)

    if paths:
        checked = sorted(PurePosixPath(p).as_posix().removeprefix("./") for p in paths)
    elif include_all:
        checked = sorted(
            f for f in tree.files if f.endswith(".md") and not f.startswith("tests/fixtures/")
        )
    else:
        checked = select_pilot_files(root_path, tree)

    anchor_cache: dict[str, set[str]] = {}
    all_findings: list[Finding] = []
    verified_total = 0

    for rel in checked:
        if rel not in tree.files:
            all_findings.append(
                Finding(
                    status="broken",
                    file=rel,
                    line=0,
                    target=rel,
                    rule="missing_source_file",
                    message=f"requested Markdown file '{rel}' not found in tracked tree",
                    repair=_suggest_case_repair(rel, tree) or "check file path",
                )
            )
            continue
        file_findings, file_verified = validate_file(
            root=root_path,
            rel_path=rel,
            tree=tree,
            anchor_cache=anchor_cache,
        )
        all_findings.extend(file_findings)
        verified_total += file_verified

    all_findings.sort(key=lambda f: (f.file, f.line, f.target, f.rule))
    return ValidationReport(
        checked_files=checked,
        verified_count=verified_total,
        findings=all_findings,
    )


def format_report(report: ValidationReport) -> str:
    """Render report using the repository's NOTE / ERROR / PASS / FAIL contract."""
    lines: list[str] = []
    for f in report.unverified:
        lines.append(f"NOTE {f.file}:{f.line} [{f.rule}] {f.target} -> {f.message}")
    for f in report.unsupported:
        repair = f" (repair: {f.repair})" if f.repair else ""
        lines.append(f"NOTE {f.file}:{f.line} [unsupported:{f.rule}] {f.target} -> {f.message}{repair}")
    for f in report.broken:
        repair = f" (repair: {f.repair})" if f.repair else ""
        lines.append(f"ERROR {f.file}:{f.line} [{f.rule}] {f.target} -> {f.message}{repair}")
    lines.append(
        f"checked files: {len(report.checked_files)}  verified: {report.verified_count}  "
        f"broken: {len(report.broken)}  unverified: {len(report.unverified)}  "
        f"unsupported: {len(report.unsupported)}"
    )
    lines.append("FAIL" if report.exit_code else "PASS")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root directory")
    parser.add_argument("--all", action="store_true", help="Scan all tracked Markdown files")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("paths", nargs="*", help="Explicit repo-relative Markdown paths")
    args = parser.parse_args(argv)

    report = validate_markdown_links(args.root, paths=args.paths or None, include_all=args.all)
    if args.json:
        payload = {
            "status": "fail" if report.exit_code else "pass",
            "checked_files": report.checked_files,
            "verified_count": report.verified_count,
            "findings": [asdict(f) for f in report.findings],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_report(report))
    return report.exit_code


if __name__ == "__main__":
    sys.exit(main())
