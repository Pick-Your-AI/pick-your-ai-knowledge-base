#!/usr/bin/env python3
"""Hand-back alignment check for Pick Your AI vocabulary hand-backs (Knowledge-Base#75).

`dictionary-gate` checks each `vocab/<file>.yaml` on its own, inside this repository. This check
compares every public hand-back with the things it points at and reports where they disagree:

  1. Reviewer path: the exact `/vocab/<file>.yaml` line in `.github/CODEOWNERS` exists and names
     the file's `lead` (same rule as `dictionary-gate`).
  2. Checklist rows: the original hand-back key has exactly one `` - [ ] `<key>` `` (or `[x]`) row on
     the tracker and on every epic listed in `dictionary/epics.json`.
  3. Local documents: each declared `local_docs` path exists on the default branch of the live
     repository. The repository is looked up under the hand-back key, then read by its immutable
     ID, so a renamed repository keeps its original hand-back file and row and still passes. When
     the original name no longer resolves at all, the one repository named by the hand-back's own
     `issues` links is used instead.

A hand-back is assessed against its declared stage: a missing document is an error for `ready`
and a warning for `draft`. A source that cannot be read (no access, rate limit, network) is
reported as UNKNOWN, never as a pass and never as missing.

Severity follows the existing gate policy: a lead that is not named on its CODEOWNERS line is a
warning, a missing CODEOWNERS entry is an error. Term conflicts and freeze decisions are out of
scope here; they go through vocabulary review.

Only files in this public repository are read. Private repositories hand back through the private
route in the organization's lifecycle register and are never looked up here.

Usage:
  python3 scripts/check_handback_alignment.py                     # every vocab/*.yaml
  python3 scripts/check_handback_alignment.py vocab/example.yaml  # only these files
  python3 scripts/check_handback_alignment.py --changed-from origin/main
Reads GH_TOKEN or GITHUB_TOKEN when set.
Exit 0 = PASS, 1 = FAIL (errors), 2 = bad input, 3 = INCONCLUSIVE (no errors, but a source
could not be read, so the result is not a pass).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML is required: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
ORG = "Pick-Your-AI"
API = "https://api.github.com"
LOCAL_DOCS = ("index", "glossary", "roadmap")
HANDLE = re.compile(r"@[A-Za-z0-9-]+(?:/[A-Za-z0-9-]+)?")
COMMENT = re.compile(r"<!--.*?-->", re.S)
ISSUE_URL = re.compile(r"^https://github\.com/([A-Za-z0-9-]+)/([A-Za-z0-9._-]+)/issues/\d+/?$")
SEVERITIES = ("error", "warning", "unknown")


@dataclass(frozen=True)
class Finding:
    severity: str  # error | warning | unknown
    code: str
    where: str  # vocab/<file>.yaml, or the issue or file that could not be read
    detail: str  # names the YAML field or the checklist row to correct

    def line(self):
        return f"{self.severity.upper()} {self.code} {self.where}: {self.detail}"


class GitHub:
    """Minimal read-only REST client. `get` returns (status, parsed JSON or None)."""

    def __init__(self, token=None, api=API):
        self.token = token
        self.api = api.rstrip("/")

    def get(self, path):
        req = urllib.request.Request(self.api + path, headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "pick-your-ai-handback-alignment",
            **({"Authorization": f"Bearer {self.token}"} if self.token else {}),
        })
        try:
            # urllib follows the 301 GitHub returns for a renamed repository.
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode("utf-8") or "null")
        except urllib.error.HTTPError as e:
            return e.code, None
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            return 0, None


def codeowners_paths(root):
    """Map vocab/<file>.yaml -> owners from .github/CODEOWNERS; None when there is no file."""
    path = root / ".github" / "CODEOWNERS"
    if not path.exists():
        return None
    owners = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("#", 1)[0].split()
        if len(parts) >= 2 and parts[0].startswith("/vocab/"):
            owners[parts[0][1:]] = parts[1:]
    return owners


def checklist_rows(body):
    """Count checklist rows per key in an issue body; rows inside HTML comments don't count."""
    text = COMMENT.sub("", body or "")
    return Counter(m.group(1) for m in re.finditer(r"(?m)^- \[[ xX]\] `([^`]+)`", text))


def is_repo_relative_path(val):
    """True when `val` is a clean repo-relative POSIX path with no traversal or URL fragments."""
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s or "://" in s or "\\" in s or s.startswith("/"):
        return False
    if re.match(r"^[A-Za-z]:", s):
        return False
    if any(ch in s for ch in ("?", "#", "\x00", "\r", "\n")):
        return False
    return not any(part in ("", ".", "..") for part in s.split("/"))


def tick_checklist_row(body, key):
    """Tick the single live checklist row for `key` outside HTML comments.

    Returns `(status, updated_body, count)` where status is one of:
    `ticked`, `already_ticked`, `missing`, or `duplicate`.
    """
    text = body or ""
    spans = [(m.start(), m.end()) for m in COMMENT.finditer(text)]
    row_re = re.compile(rf"(?m)^- \[([ xX])\] `{re.escape(key)}`")
    matches = [
        m for m in row_re.finditer(text)
        if not any(start <= m.start() < end for start, end in spans)
    ]
    if len(matches) > 1:
        return "duplicate", text, len(matches)
    if not matches:
        return "missing", text, 0
    m = matches[0]
    if m.group(1) in ("x", "X"):
        return "already_ticked", text, 1
    updated = text[:m.start()] + f"- [x] `{key}`" + text[m.end():]
    return "ticked", updated, 1


def checklist_issues(root):
    data = json.loads((root / "dictionary" / "epics.json").read_text(encoding="utf-8"))
    issues = [data["tracker"], *data.get("epics", [])]
    if not all(isinstance(n, int) for n in issues):
        raise ValueError("dictionary/epics.json: tracker and epics must be issue numbers")
    return list(dict.fromkeys(issues))


class Checker:
    def __init__(self, root, gh, org=ORG, kb_repo=None):
        self.root = Path(root)
        self.gh = gh
        self.org = org
        self.kb_repo = kb_repo or f"{org}/pick-your-ai-knowledge-base"
        self.findings = []
        self.notes = []
        self._rows = {}
        self._repos = {}

    def add(self, severity, code, where, detail):
        f = Finding(severity, code, where, detail)
        if f not in self.findings:
            self.findings.append(f)

    # -- sources -----------------------------------------------------------
    def rows(self, number):
        """Row counts for one tracker or epic issue, or None when it can't be read."""
        if number not in self._rows:
            status, issue = self.gh.get(f"/repos/{self.kb_repo}/issues/{number}")
            if status == 200 and isinstance(issue, dict):
                self._rows[number] = checklist_rows(issue.get("body"))
            else:
                self._rows[number] = None
                self.add("unknown", "handback_source_unknown", f"issue #{number}",
                         f"could not read the checklist (HTTP {status or 'error'}); its rows are not checked")
        return self._rows[number]

    def repo(self, key):
        """Resolve the live repository for a hand-back key: (id, full_name, default_branch) or status."""
        if key not in self._repos:
            status, repo = self.gh.get(f"/repos/{self.org}/{urllib.parse.quote(key, safe='.-_')}")
            if status == 200 and isinstance(repo, dict) and repo.get("id"):
                self._repos[key] = (repo["id"], repo.get("full_name", ""), repo.get("default_branch") or "main")
            else:
                self._repos[key] = status
        return self._repos[key]

    # -- checks ------------------------------------------------------------
    def check_owner(self, where, lead, owners):
        if owners is None:
            self.add("unknown", "handback_source_unknown", ".github/CODEOWNERS", "file is missing")
            return
        line = owners.get(where)
        if line is None:
            self.add("error", "handback_owner_missing", where,
                     f"no `/{where}` line in .github/CODEOWNERS; add it with the lead {lead}")
        elif not any(h in line for h in HANDLE.findall(str(lead or ""))):
            self.add("warning", "handback_lead_mismatch", where,
                     f"lead {lead} is not named on its CODEOWNERS line ({' '.join(line)})")

    def check_rows(self, where, key, issues):
        for n in issues:
            counts = self.rows(n)
            if counts is None:
                continue
            if counts[key] == 0:
                self.add("error", "handback_row_missing", where, f"issue #{n} has no checklist row `{key}`")
            elif counts[key] > 1:
                self.add("warning", "handback_row_duplicate", where,
                         f"issue #{n} has {counts[key]} checklist rows `{key}`; keep one")

    def issue_repos(self, issue_links):
        """Repository names that the hand-back's own `issues` links point at, in this organization."""
        names = set()
        for url in (issue_links or {}).values():
            m = ISSUE_URL.match(str(url or "").strip())
            if m and m.group(1).lower() == self.org.lower():
                names.add(m.group(2))
        return names

    def check_docs(self, where, key, stage, local_docs, issue_links=None):
        declared = [(k, local_docs[k].strip()) for k in LOCAL_DOCS
                    if isinstance(local_docs.get(k), str) and local_docs[k].strip()]
        if not declared:
            return
        resolved = self.repo(key)
        via_links = False
        tried = ""
        if resolved == 404:
            # No repository answers to the original name any more (for example, the rename redirect was
            # lost). Fall back to the one repository the hand-back's own issue links name, if they agree.
            linked = self.issue_repos(issue_links) - {key}
            if len(linked) == 1:
                current = linked.pop()
                fallback = self.repo(current)
                if isinstance(fallback, tuple):
                    self.notes.append(f"NOTE {where}: {self.org}/{key} not found; using {fallback[1] or current} "
                                      f"(ID {fallback[0]}) from its issues links")
                    resolved, via_links = fallback, True
                else:
                    tried = f" or {self.org}/{current} from its issues links (HTTP {fallback or 'error'})"
        if not isinstance(resolved, tuple):
            hint = "; a private repository needs a token that can read it" if 404 in (resolved,) else ""
            self.add("unknown", "handback_source_unknown", where,
                     f"could not read repository {self.org}/{key} (HTTP {resolved or 'error'}){tried}; "
                     f"local_docs not checked{hint}")
            return
        repo_id, full_name, branch = resolved
        if not via_links and full_name and full_name.lower() != f"{self.org}/{key}".lower():
            self.notes.append(f"NOTE {where}: resolved by ID {repo_id} to {full_name}")
        severity = "error" if stage == "ready" else "warning"
        for k, path in declared:
            if not is_repo_relative_path(path):
                self.add(severity, "handback_doc_missing", where,
                         f"local_docs.{k} = {path!r} is not a clean repo-relative path "
                         f"(handback: {stage or 'unset'})")
                continue
            quoted = urllib.parse.quote(path)
            ref = urllib.parse.quote(branch, safe="")
            status, item = self.gh.get(f"/repositories/{repo_id}/contents/{quoted}?ref={ref}")
            if status == 200 and isinstance(item, dict) and item.get("type") == "file":
                continue
            if status == 404 or (status == 200 and not isinstance(item, dict)) or \
                    (status == 200 and item.get("type") != "file"):
                self.add(severity, "handback_doc_missing", where,
                         f"local_docs.{k} = {path} is not a file on {full_name or key}@{branch} "
                         f"(handback: {stage or 'unset'})")
            else:
                self.add("unknown", "handback_source_unknown", where,
                         f"could not read local_docs.{k} = {path} on {full_name or key}@{branch} "
                         f"(HTTP {status or 'error'})")

    def run(self, files):
        owners = codeowners_paths(self.root)
        try:
            issues = checklist_issues(self.root)
        except (OSError, ValueError, KeyError, TypeError) as e:
            raise SystemExit(f"cannot read dictionary/epics.json: {e}") from e
        for p in files:
            where = f"vocab/{p.name}"
            try:
                v = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            except (OSError, yaml.YAMLError) as e:
                self.add("error", "handback_unreadable", where, f"cannot parse ({e.__class__.__name__}); "
                         "dictionary-gate reports the details")
                continue
            if not isinstance(v, dict):
                self.add("error", "handback_unreadable", where, "top level must be a mapping")
                continue
            key = p.stem  # the original hand-back key; a renamed repository keeps it
            stage = v.get("handback")
            self.check_owner(where, v.get("lead"), owners)
            self.check_rows(where, key, issues)
            ld = v.get("local_docs")
            links = v.get("issues")
            self.check_docs(where, key, stage, ld if isinstance(ld, dict) else {},
                            links if isinstance(links, dict) else {})
        return self.findings


def vocab_files(root, names=None, changed_from=None):
    if changed_from:
        r = subprocess.run(["git", "-C", str(root), "diff", "--name-only", "--diff-filter=ACMR",
                            f"{changed_from}...HEAD", "--", "vocab/*.yaml"], capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"git diff against {changed_from} failed: {r.stderr.strip()}")
        names = [line.strip() for line in r.stdout.splitlines() if line.strip()]
    if names is None:
        candidates = sorted((root / "vocab").glob("*.yaml"))
    else:
        candidates = [root / n for n in names]
    files = []
    for p in candidates:
        p = p.resolve()
        if p.parent != (root / "vocab").resolve() or p.suffix != ".yaml" or p.name.startswith("_"):
            continue
        if not p.exists():
            raise SystemExit(f"{p.relative_to(root)}: not found")
        files.append(p)
    return files


def scope_unknowns(findings, changed):
    """Keep an unreadable source from failing a pull request that didn't change its hand-back.

    A pull request that changes the checker re-checks every hand-back. Another repository that the
    workflow can't read (a private one, say) is no fault of that pull request, so its UNKNOWN finding
    becomes a warning there; the weekly and manual runs still report it as UNKNOWN. UNKNOWN findings
    on hand-backs the pull request changed, and on this repository's own issues, still block.
    """
    return [Finding("warning", f.code, f.where,
                    f.detail + "; this pull request doesn't change that hand-back, so it doesn't fail it")
            if f.severity == "unknown" and f.where.startswith("vocab/") and f.where not in changed else f
            for f in findings]


def outcome(findings):
    """FAIL on any error; INCONCLUSIVE when a source could not be read; otherwise PASS."""
    severities = {f.severity for f in findings}
    return "FAIL" if "error" in severities else "INCONCLUSIVE" if "unknown" in severities else "PASS"


EXIT = {"PASS": 0, "FAIL": 1, "INCONCLUSIVE": 3}


def render(findings, notes, checked, markdown=False):
    out = [f"hand-backs checked: {checked}  " +
           "  ".join(f"{s}: {sum(f.severity == s for f in findings)}" for s in SEVERITIES)]
    out += notes
    order = {s: i for i, s in enumerate(SEVERITIES)}
    for f in sorted(findings, key=lambda f: (order[f.severity], f.where, f.code, f.detail)):
        out.append(f.line())
    out.append(outcome(findings))
    text = "\n".join(out)
    return f"### Hand-back alignment\n\n```\n{text}\n```\n" if markdown else text


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="*", help="vocab/<file>.yaml paths (default: all)")
    ap.add_argument("--changed-from", metavar="REF", help="only hand-backs added or changed since REF")
    ap.add_argument("--blocking-from", metavar="REF",
                    help="check every hand-back, but an unreadable source only fails hand-backs changed since REF")
    ap.add_argument("--summary", metavar="PATH", help="also append a Markdown report to PATH")
    a = ap.parse_args(argv)
    try:
        files = vocab_files(ROOT, a.files or None, a.changed_from)
        changed = None
        if a.blocking_from:
            changed = {p.relative_to(ROOT).as_posix() for p in vocab_files(ROOT, changed_from=a.blocking_from)}
    except SystemExit as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 2
    if not files:
        print("no hand-back files to check\nPASS")
        return 0
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    checker = Checker(ROOT, GitHub(token), kb_repo=os.environ.get("GITHUB_REPOSITORY"))
    try:
        findings = checker.run(files)
        if changed is not None:
            findings = scope_unknowns(findings, changed)
    except SystemExit as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 2
    print(render(findings, checker.notes, len(files)))
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as fh:
            fh.write(render(findings, checker.notes, len(files), markdown=True))
    return EXIT[outcome(findings)]


if __name__ == "__main__":
    sys.exit(main())
