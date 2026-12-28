# /// script
# requires-python = ">=3.11"
# dependencies = ["PyYAML==6.0.5"]
# ///
"""Advisory, read-only comparison of public repository indexes and KB handbacks."""

import argparse
import base64
import json
import posixpath
import re
import subprocess
from functools import cache
from urllib.parse import quote, urlsplit

import yaml

ORG = "Pick-Your-AI"
KB = "pick-your-ai-knowledge-base"
REGISTER = "governance/repository-register.json"
TABLE_HEADERS = {"path", "source", "definition source", "location"}
FILE_STATUSES = {
    "added",
    "modified",
    "removed",
    "renamed",
    "copied",
    "changed",
    "unchanged",
}
LINK = re.compile(r"(?<![!`\\])\[([^\]]+)\]\(([^\s()]+)\)")
LINK_START = re.compile(r"(?<!!)\[[^\]]+\]\s*[\[(]")
SHA = re.compile(r"^[0-9a-f]{40}$")
THEMATIC_BREAK = re.compile(r"([*\-_])(?:[ \t]*\1){2,}[ \t]*$")
FENCE_OPEN = re.compile(r"(`{3,}|~{3,})(.*)$")
FENCE_CLOSE = re.compile(r"(`{3,}|~{3,})[ \t]*$")
ATX_HEADING = re.compile(r"#{1,6}(?:[ \t]|$)")
SETEXT_UNDERLINE = re.compile(r"(?:=+|-+)[ \t]*$")
LIST_MARKER = re.compile(r"(?:([-*+])|([0-9]{1,9})([.)]))(?=[ \t]|$)")


def _consume_spaces(line, idx, col, pad, limit=None):
    """Consume spaces and 4-column tabs up to limit columns."""
    consumed = 0
    if pad:
        take = pad if limit is None else min(pad, limit)
        pad -= take
        col += take
        consumed += take
    n = len(line)
    while idx < n and (limit is None or consumed < limit):
        ch = line[idx]
        if ch == " ":
            idx += 1
            col += 1
            consumed += 1
        elif ch == "\t":
            step = 4 - (col % 4)
            if limit is not None and consumed + step > limit:
                take = limit - consumed
                idx += 1
                col += take
                pad = step - take
                consumed += take
                break
            idx += 1
            col += step
            consumed += step
        else:
            break
    return consumed, idx, col, pad


def _unfenced_lines(text):
    """Return non-code (line_number, line) pairs per CommonMark 4.4, 4.5, and container rules."""
    containers = []
    fence = None
    in_paragraph = False
    unfenced = []

    for number, line in enumerate(text.splitlines(), 1):
        idx, col, pad = 0, 0, 0
        matched = 0
        for entry in containers:
            if entry[0] == "quote":
                indent, qidx, qcol, _ = _consume_spaces(line, idx, col, pad, limit=4)
                if indent <= 3 and qidx < len(line) and line[qidx] == ">":
                    _, idx, col, pad = _consume_spaces(
                        line, qidx + 1, qcol + 1, 0, limit=1
                    )
                    matched += 1
                else:
                    break
            else:
                req, empty_first = entry[1], entry[2]
                if not line[idx:].strip(" \t"):
                    if empty_first:
                        break
                    matched += 1
                else:
                    got, nidx, ncol, npad = _consume_spaces(
                        line, idx, col, pad, limit=req
                    )
                    if got == req:
                        idx, col, pad = nidx, ncol, npad
                        entry[2] = False
                        matched += 1
                    else:
                        break

        if fence is not None:
            fence_char, fence_len, fence_depth = fence
            if matched == fence_depth:
                indent, fidx, _, _ = _consume_spaces(line, idx, col, pad, limit=4)
                if indent <= 3:
                    closer = FENCE_CLOSE.match(line[fidx:])
                    if (
                        closer
                        and closer.group(1)[0] == fence_char
                        and len(closer.group(1)) >= fence_len
                    ):
                        fence = None
                        in_paragraph = False
                continue
            del containers[matched:]
            fence = None
            in_paragraph = False

        if not line[idx:].strip(" \t"):
            del containers[matched:]
            in_paragraph = False
            unfenced.append((number, line))
            continue

        in_code = False
        while True:
            indent, nidx, ncol, _ = _consume_spaces(line, idx, col, pad, limit=4)
            if not line[nidx:].strip(" \t"):
                del containers[matched:]
                in_paragraph = False
                break
            if indent > 3:
                if in_paragraph:
                    break
                del containers[matched:]
                in_code = True
                break

            rest = line[nidx:]
            if rest[0] == ">":
                del containers[matched:]
                _, idx, col, pad = _consume_spaces(
                    line, nidx + 1, ncol + 1, 0, limit=1
                )
                containers.append(["quote"])
                matched = len(containers)
                in_paragraph = False
                continue

            if THEMATIC_BREAK.match(rest):
                del containers[matched:]
                in_paragraph = False
                break

            opener = FENCE_OPEN.match(rest)
            if opener and (opener.group(1)[0] == "~" or "`" not in opener.group(2)):
                del containers[matched:]
                fence = (opener.group(1)[0], len(opener.group(1)), len(containers))
                in_paragraph = False
                in_code = True
                break

            if ATX_HEADING.match(rest):
                del containers[matched:]
                in_paragraph = False
                break

            lm = LIST_MARKER.match(rest)
            if lm:
                marker_len = lm.end()
                after_spaces, cidx, ccol, cpad = _consume_spaces(
                    line, nidx + marker_len, ncol + marker_len, 0
                )
                is_empty = cidx >= len(line)
                interrupting_para = in_paragraph and matched == len(containers)
                can_open = not interrupting_para or (
                    not is_empty
                    and (lm.group(2) is None or int(lm.group(2)) == 1)
                )
                if can_open:
                    if is_empty:
                        req_indent = indent + marker_len + 1
                        idx, col, pad = cidx, ccol, cpad
                    elif after_spaces <= 4:
                        req_indent = indent + marker_len + after_spaces
                        idx, col, pad = cidx, ccol, cpad
                    else:
                        req_indent = indent + marker_len + 1
                        _, idx, col, pad = _consume_spaces(
                            line, nidx + marker_len, ncol + marker_len, 0, limit=1
                        )
                    del containers[matched:]
                    containers.append(["list", req_indent, is_empty])
                    matched = len(containers)
                    in_paragraph = False
                    continue

            if matched < len(containers) and in_paragraph:
                break

            if (
                matched == len(containers)
                and in_paragraph
                and SETEXT_UNDERLINE.match(rest)
            ):
                in_paragraph = False
                break

            del containers[matched:]
            in_paragraph = True
            break

        if not in_code:
            unfenced.append((number, line))

    return unfenced, fence is not None


def local_path(target, index_path):
    """Resolve only unambiguous literal relative destinations within a repository."""
    url = urlsplit(target)
    if url.scheme or url.netloc or target.startswith(("/", "#")):
        return None
    if (
        url.query
        or not url.path
        or any(c in url.path for c in "%`\\<>")
        or not url.path.isprintable()
    ):
        raise ValueError("unsupported link destination")
    path = posixpath.normpath(posixpath.join(posixpath.dirname(index_path), url.path))
    if path in (".", "..") or path.startswith("../"):
        raise ValueError("link escapes repository")
    return path.rstrip("/")


def parse_index(text, index_path):
    """Return unique supported paths and review notices, without guessing syntax."""
    paths, flagged = set(), {}

    def flag(reason, number):
        flagged.setdefault(reason, []).append(str(number))

    heading, table = "", False
    unfenced, unterminated = _unfenced_lines(text)
    prev_number = 0
    for number, line in unfenced:
        if prev_number and number != prev_number + 1:
            table = False
        prev_number = number
        stripped = line.strip()
        if not stripped:
            table = False
            continue
        h = re.match(r"^#{1,6}\s+(.+)$", stripped)
        if h:
            heading = h.group(1).lower()
            table = False
            continue
        if re.match(r"^:?-+:?\s*\|", stripped):
            flag("unsupported table without leading pipe", number)
            continue
        bullet = re.match(r"^[-*+]\s+", stripped)
        if stripped.startswith("|"):
            content = stripped[1:].split("|", 1)[0].strip()
            if content.lower() in TABLE_HEADERS:
                table = True
                continue
            if re.fullmatch(r"[| :\-]+", stripped):
                continue
            if not table:
                flag("unsupported table", number)
                continue
        else:
            table = False
            content = stripped[bullet.end() :] if bullet else stripped
        # A valid link can share a line with a reference, title or other
        # unsupported destination. Do not silently count only the first.
        if LINK_START.search(LINK.sub("", content)):
            flag("unsupported link syntax", number)
            continue
        if not table and not bullet:
            # Inline links in prose are not individual index entries.
            if re.match(r"^\d+[.)]\s+", stripped) and (
                LINK.search(stripped) or "[" in stripped
            ):
                flag("unsupported numbered entry", number)
            elif LINK.search(stripped) and not stripped.startswith(">"):
                flag("navigation/prose link for review", number)
            continue
        links = LINK.findall(content)
        if len(links) > 1:
            flag("grouped links for review", number)
            continue
        if table and not LINK.fullmatch(content):
            flag("unsupported table row", number)
            continue
        if not links:
            if "[" in content:
                flag("unsupported link syntax", number)
            continue
        if re.search(r"\b(nav|navigation|contents|quick links)\b", heading):
            flag("navigation link for review", number)
            continue
        try:
            path = local_path(links[0][1], index_path)
        except ValueError:
            flag("unsupported link destination", number)
            continue
        if path:
            paths.add(path)
    notices = [
        f"{reason} (line{'s' if len(lines) > 1 else ''} {', '.join(lines)})"
        for reason, lines in flagged.items()
    ]
    if unterminated:
        notices.append("unterminated code fence")
    if not paths:
        notices.append("unsupported index: no recognizable entries")
    return paths, notices


def compare(source_paths, declared_paths, tree_paths, complete=True):
    """Independent set comparison; unknown observations are None, never empty sets."""

    def norm(values):
        return {p.rstrip("/") for p in values}

    source, declared = norm(source_paths), norm(declared_paths)
    tree = norm(tree_paths) if tree_paths is not None else None
    return {
        "covered": source & declared & tree if complete and tree is not None else None,
        "unlisted": (source & tree) - declared
        if complete and tree is not None
        else None,
        "broken": declared - tree if tree is not None else None,
        "source_absent": source - tree if complete and tree is not None else None,
    }


class GitHub:
    """Only public GitHub reads. Exceptions are converted to unknown by the report."""

    def get(self, endpoint, *, pages=False):
        command = ["gh", "api", "--hostname", "github.com", endpoint]
        if pages:
            command += ["--paginate", "--slurp"]
        raw = subprocess.check_output(
            command, stderr=subprocess.PIPE, text=True, timeout=90
        )
        data = json.loads(raw)
        if pages:
            if (
                not isinstance(data, list)
                or not data
                or any(not isinstance(p, list) for p in data)
            ):
                raise ValueError("incomplete paginated result")
            rows = [row for page in data for row in page]
            if any(not isinstance(row, dict) for row in rows):
                raise ValueError("invalid row in paginated result")
            return rows
        if not isinstance(data, dict):
            raise TypeError("expected a GitHub object")
        return data

    def blob(self, repo, path, sha):
        result = self.get(f"repos/{ORG}/{repo}/contents/{quote(path)}?ref={sha}")
        if result.get("encoding") != "base64" or not isinstance(
            result.get("content"), str
        ):
            raise ValueError("unreadable blob")
        data = base64.b64decode("".join(result["content"].split()), validate=True)
        if result.get("size") != len(data):
            raise ValueError("incomplete blob")
        return data.decode("utf-8")

    def tree(self, repo, sha):
        result = self.get(f"repos/{ORG}/{repo}/git/trees/{sha}?recursive=1")
        if result.get("truncated") is not False or not isinstance(
            result.get("tree"), list
        ):
            raise ValueError("incomplete tree")
        if any(
            not isinstance(item, dict)
            or item.get("type") not in ("tree", "blob")
            or not isinstance(item.get("path"), str)
            for item in result["tree"]
        ):
            raise ValueError("unsupported source tree entry")
        return {item["path"] for item in result["tree"]}

    def prs(self, repo):
        return self.get(f"repos/{ORG}/{repo}/pulls?state=open&per_page=100", pages=True)

    def files(self, repo, number):
        return self.get(
            f"repos/{ORG}/{repo}/pulls/{number}/files?per_page=100", pages=True
        )

    def review(self, repo, number, expected_head):
        """Read GitHub's review decision for the specific proposal head."""
        query = """
        query($owner: String!, $name: String!, $number: Int!) {
          repository(owner: $owner, name: $name) {
            pullRequest(number: $number) { headRefOid state reviewDecision }
          }
        }"""
        raw = subprocess.check_output(
            [
                "gh",
                "api",
                "--hostname",
                "github.com",
                "graphql",
                "-f",
                f"query={query}",
                "-f",
                f"owner={ORG}",
                "-f",
                f"name={repo}",
                "-F",
                f"number={number}",
            ],
            stderr=subprocess.PIPE,
            text=True,
            timeout=90,
        )
        response = json.loads(raw)
        pr = response["data"]["repository"]["pullRequest"]
        if (
            response.get("errors")
            or pr["headRefOid"] != expected_head
            or pr["state"] != "OPEN"
        ):
            return "unknown"
        return pr["reviewDecision"] or "no review decision"


def gh_errors():
    return (
        OSError,
        subprocess.SubprocessError,
        ValueError,
        KeyError,
        TypeError,
        RecursionError,
        OverflowError,
        yaml.YAMLError,
    )


def safe(call, default=None):
    try:
        return call()
    except gh_errors():
        return default


def open_prs(api, repo):
    prs = api.prs(repo)
    if (
        not isinstance(prs, list)
        or any(
            not isinstance(pr, dict)
            or type(pr.get("number")) is not int
            or pr["number"] < 1
            for pr in prs
        )
        or len({pr["number"] for pr in prs}) != len(prs)
    ):
        raise ValueError("invalid or duplicate PR number")
    return prs


def checked_files(api, repo, pr):
    """Reject capped, stale or incomplete file lists instead of assuming no match."""
    files = api.files(repo, pr["number"])
    detail = api.get(f"repos/{ORG}/{repo}/pulls/{pr['number']}")
    if (
        not isinstance(files, list)
        or not isinstance(detail, dict)
        or detail.get("state") != "open"
        or type(detail.get("changed_files")) is not int
        or detail["changed_files"] != len(files)
        or not isinstance(pr.get("head"), dict)
        or not isinstance(pr["head"].get("sha"), str)
        or not pr["head"]["sha"]
        or not isinstance(detail.get("head"), dict)
        or detail["head"].get("sha") != pr["head"]["sha"]
        or any(
            not isinstance(f, dict)
            or not isinstance(f.get("filename"), str)
            or not f["filename"]
            or f.get("status") not in FILE_STATUSES
            or (f["status"] == "renamed" and not f.get("previous_filename"))
            for f in files
        )
        or len({f["filename"] for f in files}) != len(files)
    ):
        raise ValueError("incomplete or stale PR file list")
    return files


def resolve_targets(register, repos, source=None):
    """Match immutable IDs; retain register's legacy submission path."""
    rows = register.get("repositories")
    if not isinstance(rows, list) or not rows:
        raise ValueError("incomplete register")
    by_id = {
        r["id"]: r
        for r in repos
        if isinstance(r, dict)
        and r.get("private") is False
        and type(r.get("id")) is int
        and isinstance(r.get("name"), str)
        and r["name"]
    }
    targets = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("visibility"), str):
            raise TypeError("invalid register row")
        if row["visibility"] != "public":
            continue
        vocab = row.get("vocabulary")
        if (
            type(row.get("id")) is not int
            or not isinstance(vocab, dict)
            or not vocab.get("state")
        ):
            raise ValueError("incomplete public register row")
        if vocab["state"] != "handback":
            continue
        if source and row["id"] != source[0]:
            continue
        path = vocab.get("path")
        if not isinstance(path, str) or not re.fullmatch(r"vocab/[\w.-]+\.yaml", path):
            targets.append((row, None, None))
        else:
            targets.append((row, by_id.get(row["id"]), path))
    return targets


class SubmissionLoader(yaml.SafeLoader):
    """Reject duplicate mapping keys before an index or path silently disappears."""

    def construct_mapping(self, node, deep=False):
        mapping = super().construct_mapping(node, deep=deep)
        if len(mapping) != len(node.value):
            raise yaml.YAMLError("duplicate key in submission")
        return mapping


def submission(api, sha, path, kb_tree):
    if kb_tree is None:
        return None, "unknown: receiving tree unavailable"
    if path not in kb_tree:
        return None, "absent"
    text = safe(lambda: api.blob(KB, path, sha))
    if text is None:
        return None, "unknown: submission unreadable"
    try:
        doc = yaml.load(text, Loader=SubmissionLoader)
        if not isinstance(doc, dict) or not isinstance(doc.get("index"), list):
            raise TypeError("missing index list")
        if any(
            not isinstance(r, dict)
            or not isinstance(r.get("path"), str)
            or not r["path"]
            or r["path"].startswith("/")
            or any(part in (".", "..") for part in r["path"].split("/"))
            or not r["path"].isprintable()
            or posixpath.normpath(r["path"].rstrip("/")) != r["path"].rstrip("/")
            or any(c in r["path"] for c in "?#%`\\")
            for r in doc["index"]
        ):
            raise ValueError("invalid index rows")
        return doc, None
    except gh_errors():
        return None, "unknown: unsupported submission"


def fmt_paths(paths):
    if paths is None:
        return "unknown"
    return ", ".join(f"`{p}`" for p in sorted(paths)) if paths else "none"


def source_proposals(api, name, all_prs, known_files, selected_pr):
    """List candidate source changes, reusing the KB inventory when KB is the source."""
    reuse = name == KB and selected_pr is None
    prs = all_prs if reuse else open_prs(api, name)
    changes = []
    for pr in prs:
        files = (
            known_files[pr["number"]]
            if reuse
            else safe(lambda pr=pr: checked_files(api, name, pr))
        )
        paths = (
            None
            if files is None
            else {f["filename"] for f in files if f["status"] != "removed"}
        )
        changes.append((pr, paths))
    if changes and all(paths is None for _, paths in changes):
        return None
    return changes


def fmt_matches(matches, incomplete, selected=False):
    if matches:
        return ", ".join(matches) + (
            " (additional matches unknown)" if incomplete else ""
        )
    if incomplete:
        return "unknown"
    return "none in selected PR" if selected else "none"


def source_matches(name, missing, changes):
    incomplete = changes is None or any(files is None for _, files in changes)
    matches = [
        f"[#{pr['number']}](https://github.com/{ORG}/{name}/pull/{pr['number']})"
        for pr, files in changes or []
        if files
        and (missing in files or any(f.startswith(missing + "/") for f in files))
    ]
    return f"  - `{missing}` source PRs: {fmt_matches(matches, incomplete)}"


def build_report(api, source=None, receiving=None, pr_number=None):
    """Build a report from an injectable GitHub client; source is (repository ID, SHA)."""

    @cache
    def read_index(name, index_path, head):
        text = safe(lambda: api.blob(name, index_path, head))
        return parse_index(text, index_path) if text is not None else None

    out = [
        "# Source index coverage",
        "",
        "This advisory report compares each receiving revision independently.",
        "Counts cover supported individual links only. Review grouped and navigation links separately.",
        "",
    ]
    repos = safe(
        lambda: api.get(f"orgs/{ORG}/repos?type=public&per_page=100", pages=True)
    )
    hub = safe(lambda: api.get(f"repos/{ORG}/.github"))
    kb = safe(lambda: api.get(f"repos/{ORG}/{KB}"))
    if (
        repos is None
        or not hub
        or hub.get("private") is not False
        or not kb
        or kb.get("private") is not False
    ):
        return "\n".join(out + ["Unknown: public repository discovery failed.", ""])
    hub_sha = safe(
        lambda: api.get(f"repos/{ORG}/.github/commits/{hub['default_branch']}")["sha"]
    )
    kb_sha = receiving or safe(
        lambda: api.get(f"repos/{ORG}/{KB}/commits/{kb['default_branch']}")["sha"]
    )
    if not hub_sha or not kb_sha:
        return "\n".join(
            out + ["Unknown: could not pin register or receiving revision.", ""]
        )
    register = safe(lambda: json.loads(api.blob(".github", REGISTER, hub_sha)))
    if (
        not isinstance(register, dict)
        or register.get("schema_version") != 1
        or register.get("organization_id") != 343423069
        or (targets := safe(lambda: resolve_targets(register, repos, source))) is None
    ):
        return "\n".join(
            out + ["Unknown: public register unavailable or unsupported.", ""]
        )
    out += [f"Register `{hub_sha}` · Knowledge Base `{kb_sha}`", ""]
    if source and not targets:
        return "\n".join(
            out + ["Unknown: source ID is not registered for a public handback.", ""]
        )
    prs = safe(lambda: open_prs(api, KB))
    prs_incomplete = prs is None
    if prs is None:
        out += ["Unknown: open Knowledge Base proposals could not be listed.", ""]
        prs = []
    elif pr_number:
        out += [f"Proposal matching is limited to PR #{pr_number}.", ""]
        prs = [p for p in prs if p.get("number") == pr_number]
        if not prs:
            prs_incomplete = True
            out += [f"Unknown: PR #{pr_number} is not in the open proposal list.", ""]
    pr_files = {}
    for pr in prs:
        n = pr["number"]
        files = safe(lambda pr=pr: checked_files(api, KB, pr))
        pr_files[n] = files
        if files is None:
            out += [
                f"Unknown: changed files for Knowledge Base PR #{n} unavailable; affected submissions cannot be identified.",
                "",
            ]
    main_tree = safe(lambda: api.tree(KB, kb_sha))
    tree_cache = {kb_sha: main_tree}

    @cache
    def source_changes(name):
        if name == KB and prs_incomplete and pr_number is None:
            return None
        return safe(lambda: source_proposals(api, name, prs, pr_files, pr_number))

    for record, repo, path in targets:
        if not repo or not path:
            out += [
                f"## Registered repository ID {record.get('id', 'unknown')}",
                "",
                "Unknown: public repository or legacy submission path unavailable.",
                "",
            ]
            continue
        name = repo["name"]
        head = (
            source[1]
            if source
            else safe(
                lambda name=name, repo=repo: api.get(
                    f"repos/{ORG}/{name}/commits/{repo['default_branch']}"
                )["sha"]
            )
        )
        out += [
            f"## {name} · `{path}`",
            "",
            f"Source revision: `{head or 'unknown'}`",
            "",
        ]
        if not head:
            out += ["Unknown: source revision unavailable.", ""]
            continue
        tree = safe(lambda name=name, head=head: api.tree(name, head))
        snapshots = [("main", kb_sha, None, main_tree)]
        for pr in prs:
            files = pr_files[pr["number"]]
            if files is None or not any(
                f.get("filename") == path or f.get("previous_filename") == path
                for f in files
            ):
                continue
            # checked_files verified the head and changed files.
            sha = pr["head"]["sha"]
            if sha not in tree_cache:
                tree_cache[sha] = safe(lambda sha=sha: api.tree(KB, sha))
            snapshots.append(
                (
                    f"[PR #{pr['number']}](https://github.com/{ORG}/{KB}/pull/{pr['number']})",
                    sha,
                    pr,
                    tree_cache[sha],
                )
            )
        docs = [
            (label, sha, pr, *submission(api, sha, path, tr))
            for label, sha, pr, tr in snapshots
        ]
        for label, sha, pr, doc, error in docs:
            out += [f"### {label} · `{sha}`", ""]
            if pr:
                review = safe(
                    lambda pr=pr, sha=sha: api.review(KB, pr["number"], sha), "unknown"
                )
                out += [
                    f"GitHub review: {'draft; ' if pr.get('draft') else ''}{review}."
                ]
            if error:
                out += [f"Submission: {error}.", ""]
                continue
            status = doc.get("handback")
            if status not in ("ready", "draft"):
                status = "unknown"
            freeze = doc.get("freeze_request")
            requested = len(freeze) if isinstance(freeze, list) else "unknown"
            out += [
                f"YAML readiness: handback={status}, requested freezes={requested}."
            ]
            declared = {r["path"] for r in doc["index"]}
            broken = compare(set(), declared, tree)["broken"]
            out += [
                f"- Declared paths absent from source ({len(broken) if broken is not None else 'unknown'}): {fmt_paths(broken)}"
            ]
            for missing in sorted(broken or set()):
                out.append(source_matches(name, missing, source_changes(name)))
            index_path = (
                (doc.get("local_docs") or {}).get("index")
                if isinstance(doc.get("local_docs"), dict)
                else None
            )
            if not isinstance(index_path, str) or tree is None:
                out += [
                    "- Source index coverage: unknown (source tree or index declaration unavailable).",
                    "",
                ]
                continue
            index = read_index(name, index_path, head) if index_path in tree else None
            if index is None:
                out += [
                    "- Source index coverage: unknown (source index unavailable at pinned revision).",
                    "",
                ]
                continue
            linked, notices = index
            # Grouped/navigation links are excluded deliberately. Unsupported syntax makes completeness unknown.
            unsupported = any(
                "unsupported" in n or "unterminated" in n for n in notices
            )
            result = compare(linked, declared, tree, not unsupported)
            if notices:
                out += ["- Review index syntax: " + "; ".join(notices)]
            covered = result["covered"]
            out += [f"- Covered: {len(covered) if covered is not None else 'unknown'}"]
            if covered:
                out += ["  - Covered paths: " + fmt_paths(covered)]
            for key, title in (
                ("source_absent", "Source links absent from source tree"),
                ("unlisted", "Existing source links without individual entries"),
            ):
                value = result[key]
                out += [
                    f"- {title} ({len(value) if value is not None else 'unknown'}): {fmt_paths(value)}"
                ]
                if key == "source_absent" and value:
                    for missing in sorted(value - broken):
                        out.append(source_matches(name, missing, source_changes(name)))
            # Group paths by matching proposal to keep large indexes readable.
            groups = {}
            nested = set()
            for missing in sorted(result["unlisted"] or set()):
                if any(missing.startswith(d.rstrip("/") + "/") for d in declared):
                    nested.add(missing)
                matches = tuple(
                    f"[#{other['number']}](https://github.com/{ORG}/{KB}/pull/{other['number']})"
                    for _, _, other, candidate, err in docs
                    if other
                    and not err
                    and any(
                        r["path"].rstrip("/") == missing for r in candidate["index"]
                    )
                )
                groups.setdefault(matches, set()).add(missing)
            unknown_prs = (
                prs_incomplete
                or any(v is None for v in pr_files.values())
                or any(
                    other and err and err != "absent" for _, _, other, _, err in docs
                )
            )
            for matches, paths in groups.items():
                match_text = fmt_matches(matches, unknown_prs, pr_number)
                affected = fmt_paths(paths) if len(groups) > 1 else "all paths above"
                out += [f"  - KB proposals {match_text}: {affected}"]
            if nested:
                out += [
                    f"- Review possible grouping under a declared directory: {fmt_paths(nested)}"
                ]
            out.append("")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", help="registered repository ID@40-character commit SHA"
    )
    parser.add_argument("--receiving", help="40-character Knowledge Base commit SHA")
    parser.add_argument("--pr", type=int, help="limit proposals to this open PR number")
    args = parser.parse_args()
    if args.pr is not None and args.pr < 1:
        parser.error("--pr must be a positive pull request number")
    source = None
    if args.source:
        match = re.fullmatch(r"(\d+)@([0-9a-f]{40})", args.source)
        if not match:
            parser.error("--source must be ID@40-character lowercase commit SHA")
        source = (int(match.group(1)), match.group(2))
    if args.receiving and not SHA.fullmatch(args.receiving):
        parser.error("--receiving must be a 40-character lowercase commit SHA")
    print(build_report(GitHub(), source, args.receiving, args.pr))


if __name__ == "__main__":
    main()
