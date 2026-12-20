# /// script
# requires-python = ">=3.11"
# dependencies = ["PyYAML==6.0.2"]
# ///
"""Advisory, read-only comparison of public repository indexes and KB handbacks."""

import argparse
import base64
import json
import posixpath
import re
import subprocess
from urllib.parse import quote, urlsplit

import yaml

ORG = "Pick-Your-AI"
KB = "pick-your-ai-knowledge-base"
REGISTER = "governance/repository-register.json"
TABLE_HEADERS = {"path", "source", "definition source", "location"}
LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^\s()]+)\)")
SHA = re.compile(r"^[0-9a-f]{40}$")


def local_path(target, index_path):
    """Resolve only unambiguous literal relative destinations within a repository."""
    url = urlsplit(target)
    if url.scheme or url.netloc or target.startswith(("/", "#")):
        return None
    if (
        url.query
        or not url.path
        or any(c in url.path for c in "%`\\")
        or not url.path.isprintable()
    ):
        raise ValueError("unsupported link destination")
    path = posixpath.normpath(posixpath.join(posixpath.dirname(index_path), url.path))
    if path in (".", "..") or path.startswith("../"):
        raise ValueError("link escapes repository")
    return path.rstrip("/")


def parse_index(text, index_path):
    """Return unique supported paths and review notices, without guessing syntax."""
    paths, notices = set(), []
    heading, fenced, table = "", False, False
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if re.match(r"^(```|~~~)", stripped):
            fenced = not fenced
            continue
        if fenced:
            continue
        if not stripped:
            table = False
            continue
        h = re.match(r"^#{1,6}\s+(.+)$", stripped)
        if h:
            heading = h.group(1).lower()
            table = False
            continue
        if stripped.startswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if cells and cells[0].lower() in TABLE_HEADERS:
                table = True
                continue
            if re.fullmatch(r"[| :\-]+", stripped):
                continue
            if not table:
                notices.append(f"line {number}: unsupported table")
                continue
            content = cells[0] if cells else ""
            # Only a literal link occupying the first column is supported.
            if len(LINK.findall(content)) > 1:
                notices.append(f"line {number}: grouped links in table for review")
                continue
            if not LINK.fullmatch(content):
                notices.append(f"line {number}: unsupported table row")
                continue
        elif re.match(r"^[-*+]\s+", stripped):
            content = re.sub(r"^[-*+]\s+", "", stripped)
        else:
            # Inline links in prose are not individual index entries.
            if re.match(r"^\d+[.)]\s+", stripped) and (
                LINK.search(stripped) or "[" in stripped
            ):
                notices.append(f"line {number}: unsupported numbered entry")
            elif LINK.search(stripped) and not stripped.startswith(">"):
                notices.append(f"line {number}: navigation/prose link for review")
            elif re.search(r"\[[^\]]+\]\s*\[", stripped):
                notices.append(f"line {number}: unsupported reference link")
            continue
        links = LINK.findall(content)
        if re.search(r"\[[^\]]+\]\s*\[[^\]]*\]", content):
            notices.append(f"line {number}: unsupported reference link")
            continue
        if len(links) > 1:
            notices.append(f"line {number}: grouped links for review")
            continue
        if not links:
            if "[" in content:
                notices.append(f"line {number}: unsupported link syntax")
            continue
        if re.search(r"\b(nav|navigation|contents|quick links)\b", heading):
            notices.append(f"line {number}: navigation link for review")
            continue
        try:
            path = local_path(links[0][1], index_path)
        except ValueError:
            notices.append(f"line {number}: unsupported link destination")
            continue
        if path:
            paths.add(path)
    if fenced:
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
        UnicodeError,
        json.JSONDecodeError,
        yaml.YAMLError,
    )


def safe(call, default=None):
    try:
        return call()
    except gh_errors():
        return default


def checked_files(api, repo, pr):
    """Reject capped, stale or incomplete file lists instead of assuming no match."""
    files = api.files(repo, pr["number"])
    detail = api.get(f"repos/{ORG}/{repo}/pulls/{pr['number']}")
    if (
        not isinstance(files, list)
        or detail.get("state") != "open"
        or not isinstance(detail.get("changed_files"), int)
        or detail["changed_files"] != len(files)
        or not (pr.get("head") or {}).get("sha")
        or (detail.get("head") or {}).get("sha") != pr["head"]["sha"]
        or any(not f.get("filename") or not f.get("status") for f in files)
        or len({f["filename"] for f in files}) != len(files)
    ):
        raise ValueError("incomplete or stale PR file list")
    return files


def resolve_targets(register, repos, source=None):
    """Match immutable IDs; retain register's legacy submission path."""
    by_id = {r["id"]: r for r in repos if r.get("private") is False}
    targets = []
    for row in register.get("repositories", []):
        if (
            row.get("visibility") != "public"
            or (row.get("vocabulary") or {}).get("state") != "handback"
        ):
            continue
        if source and row.get("id") != source[0]:
            continue
        path = (row.get("vocabulary") or {}).get("path")
        if not isinstance(path, str) or not re.fullmatch(r"vocab/[\w.-]+\.yaml", path):
            targets.append((row, None, None))
        else:
            targets.append((row, by_id.get(row.get("id")), path))
    return targets


def submission(api, sha, path, kb_tree):
    if kb_tree is None:
        return None, "unknown: receiving tree unavailable"
    if path not in kb_tree:
        return None, "absent"
    text = safe(lambda: api.blob(KB, path, sha))
    if text is None:
        return None, "unknown: submission unreadable"
    try:
        doc = yaml.safe_load(text)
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
    prs = all_prs if reuse else api.prs(name)
    changes = []
    for pr in prs:
        files = known_files[pr["number"]] if reuse else checked_files(api, name, pr)
        if files is None:
            return None
        changes.append((pr, {f["filename"] for f in files if f["status"] != "removed"}))
    return changes


def build_report(api, source=None, receiving=None, pr_number=None):
    """Build a report from an injectable GitHub client; source is (repository ID, SHA)."""
    out = [
        "# Source index coverage",
        "",
        "This advisory report compares each receiving revision independently.",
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
    ):
        return "\n".join(
            out + ["Unknown: public register unavailable or unsupported.", ""]
        )
    out += [f"Register `{hub_sha}` · Knowledge Base `{kb_sha}`", ""]
    targets = resolve_targets(register, repos, source)
    if source and not targets:
        return "\n".join(
            out + ["Unknown: source ID is not registered for a public handback.", ""]
        )
    prs = safe(lambda: api.prs(KB))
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
            sha = pr["head"][
                "sha"
            ]  # checked_files verified the head and changed files.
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
        needs_source_prs = tree is not None and any(
            doc
            and compare(set(), {row["path"] for row in doc["index"]}, tree)["broken"]
            for _, _, _, doc, _ in docs
        )
        source_changes = None
        if needs_source_prs and not (
            name == KB and prs_incomplete and pr_number is None
        ):
            source_changes = safe(
                lambda name=name: source_proposals(api, name, prs, pr_files, pr_number)
            )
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
                matches = (
                    None
                    if source_changes is None
                    else [
                        f"[#{p['number']}](https://github.com/{ORG}/{name}/pull/{p['number']})"
                        for p, files in source_changes
                        if missing in files
                        or any(
                            isinstance(f, str) and f.startswith(missing + "/")
                            for f in files
                        )
                    ]
                )
                out += [
                    f"  - `{missing}` source PRs: {', '.join(matches) if matches else ('unknown' if matches is None else 'none')}"
                ]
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
            index = (
                safe(
                    lambda name=name, index_path=index_path, head=head: api.blob(
                        name, index_path, head
                    )
                )
                if index_path in tree
                else None
            )
            if index is None:
                out += [
                    "- Source index coverage: unknown (source index unavailable at pinned revision).",
                    "",
                ]
                continue
            linked, notices = parse_index(index, index_path)
            # Grouped/navigation links are excluded deliberately. Unsupported syntax makes completeness unknown.
            unsupported = any(
                "unsupported" in n or "unterminated" in n for n in notices
            )
            result = compare(linked, declared, tree, not unsupported)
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
                match_text = (
                    ", ".join(matches)
                    if matches
                    else (
                        "unknown"
                        if unknown_prs
                        else ("none in selected PR" if pr_number else "none")
                    )
                )
                if matches and unknown_prs:
                    match_text += " (additional matches unknown)"
                affected = fmt_paths(paths) if len(groups) > 1 else "all paths above"
                out += [f"  - KB proposals {match_text}: {affected}"]
            if nested:
                out += [
                    f"- Review possible grouping under a declared directory: {fmt_paths(nested)}"
                ]
            if notices:
                out += ["- Review index syntax: " + "; ".join(notices)]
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
