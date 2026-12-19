"""Audit local snapshots of the Knowledge Base hand-back tracker and epics.

Run from a Knowledge Base checkout. Supply the default branch ref, one JSON
file per issue (number and body), and a JSON array of active repositories
(name, optional isArchived). The optional renames file maps verified former
names directly to current inventory names. Output is a local JSON report and
may contain private repository names. No network, issue or workflow writes.

Exit 0 when the tracker and epics match the committed hand-backs, 1 when
review findings exist, and 2 for incomplete or invalid inputs. Inventory-only
names are reported separately: changing campaign scope requires a decision.
"""

import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import yaml


NAME = re.compile(r"[A-Za-z0-9._-]+")
ROW = re.compile(r"^- \[([ xX])\] `([A-Za-z0-9._-]+)`(?=[:\s]|$)")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
INLINE_OR_COMMENT = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)|<!--")


def name_key(value):
    if not isinstance(value, str) or not NAME.fullmatch(value):
        raise ValueError("Invalid repository name")
    return value.lower()


def visible_lines(body):
    """Exclude fenced blocks and comments from the campaign checklist syntax."""
    fence = ""
    in_comment = False
    for raw in body.splitlines():
        if fence:
            if re.fullmatch(rf" {{0,3}}{re.escape(fence[0])}{{{len(fence)},}}\s*", raw):
                fence = ""
            continue
        if not in_comment:
            match = FENCE.match(raw)
            if match and (match[1].startswith("~") or "`" not in raw[match.end():]):
                fence = match[1]
                continue

        # A line that starts in a comment cannot begin a Markdown heading or list.
        started_hidden = in_comment or raw.lstrip().startswith("<!--")
        visible = []
        while raw:
            if in_comment:
                _, closing, raw = raw.partition("-->")
                in_comment = not closing
            else:
                # A paired inline code span may quote the comment opener literally.
                token = INLINE_OR_COMMENT.search(raw)
                if not token:
                    visible.append(raw)
                    break
                visible.append(raw[:token.start()])
                in_comment = token[0] == "<!--"
                if not in_comment:
                    visible.append(token[0])
                raw = raw[token.end():]
        if not started_hidden:
            yield "".join(visible)


def parse_rows(body, heading):
    """Read the named campaign section; quoted examples are not checklist rows."""
    if not isinstance(body, str):
        raise ValueError("Expected an issue body")
    rows = []
    active = False
    found = False
    for raw in visible_lines(body):
        if re.match(r"^#{1,2}\s", raw):
            active = raw.rstrip() == "## " + heading
            if active and found:
                raise ValueError("Duplicate checklist section")
            found |= active
        if active:
            row = ROW.match(raw)
            if row:
                rows.append((row[2], row[1].lower() == "x"))
            elif raw.startswith("- ["):
                raise ValueError("Malformed checklist row")
    if not found:
        raise ValueError("Missing checklist section")
    return rows


def git(*args):
    env = {**os.environ, "GIT_ALLOW_PROTOCOL": ""}
    return subprocess.run(["git", "--no-lazy-fetch", *args], check=True,
                          capture_output=True, env=env).stdout


class GitPrerequisiteError(Exception):
    """The local Git cannot run without lazy fetching."""


def require_no_lazy_fetch():
    probe = subprocess.run(["git", "--no-lazy-fetch", "version"], capture_output=True,
                           env={**os.environ, "GIT_ALLOW_PROTOCOL": ""})
    if probe.returncode != 0:
        raise GitPrerequisiteError()


def load_snapshot(ref):
    commit = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    policy = json.loads(git("show", commit + ":dictionary/epics.json"))
    entries = git("ls-tree", "-z", commit + ":vocab").split(b"\0")
    handbacks = []
    for entry in entries:
        if not entry:
            continue
        meta, filename = entry.decode().split("\t", 1)
        if filename.startswith("_") or not filename.endswith(".yaml"):
            continue
        mode, kind, oid = meta.split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise ValueError("Hand-back is not a regular file: " + filename)
        record = yaml.safe_load(git("cat-file", "blob", oid))
        stem = filename[:-5]
        name_key(stem)
        if not isinstance(record, dict) or record.get("repo") != stem or record.get("handback") not in ("ready", "draft"):
            raise ValueError("Invalid repo or handback state: " + filename)
        handbacks.append((stem, record["handback"]))
    return commit, policy, handbacks


def reconcile(policy, handbacks, issues, inventory, renames):
    active = {}
    for record in inventory:
        if not isinstance(record, dict) or type(record.get("isArchived", False)) is not bool:
            raise ValueError("Invalid inventory record")
        if record.get("isArchived"):
            continue
        key = name_key(record.get("name"))
        if key in active:
            raise ValueError("Duplicate inventory name: " + key)
        active[key] = record["name"]

    aliases = {}
    for old, new in renames.items():
        key, target = name_key(old), name_key(new)
        if key in aliases or key in active or target not in active:
            raise ValueError("Rename must map a distinct former name to an active inventory name")
        aliases[key] = target

    findings = []

    def canonical(name, location):
        key = name_key(name)
        if key in aliases:
            findings.append({"kind": "renamed", "location": location, "old": name,
                             "current": active[aliases[key]]})
        return aliases.get(key, key)

    states = defaultdict(list)
    for name, state in handbacks:
        states[canonical(name, "vocab")].append(state)
    for key, values in states.items():
        if len(values) > 1:
            findings.append({"kind": "duplicate_handback", "repo": key})

    tracker = policy["tracker"]
    targets = [tracker, *policy["epics"]]
    if len(targets) != len(set(targets)) or not all(type(n) is int and n > 0 for n in targets):
        raise ValueError("Invalid tracker or epic numbers")
    checklists = {}
    for issue in issues:
        number = issue["number"]
        if type(number) is not int:
            raise ValueError("Expected an integer issue number")
        if number not in targets:
            continue
        if number in checklists:
            raise ValueError("Duplicate issue export: " + str(number))
        by_name = defaultdict(list)
        for name, checked in parse_rows(issue["body"], "Hand-back status" if number == tracker else "Repos"):
            by_name[canonical(name, number)].append(checked)
        checklists[number] = by_name
    if set(targets) != set(checklists):
        raise ValueError("Missing issue exports: " + str(sorted(set(targets) - set(checklists))))

    roster = set(checklists[tracker])
    for number in targets:
        rows = checklists[number]
        if not rows:
            findings.append({"kind": "empty_checklist", "issue": number})
        for key in sorted(roster - set(rows)):
            findings.append({"kind": "missing_row", "issue": number, "repo": key})
        for key, checks in rows.items():
            if key not in roster:
                findings.append({"kind": "absent_from_tracker", "issue": number, "repo": key})
            if len(checks) > 1:
                findings.append({"kind": "duplicate_row", "issue": number, "repo": key})
            values = states.get(key, [])
            if len(values) > 1:
                continue
            state = values[0] if values else "missing"
            if state == "ready" and False in checks:
                findings.append({"kind": "ready_unchecked", "issue": number, "repo": key})
            if state != "ready" and True in checks:
                findings.append({"kind": "checked_without_ready", "issue": number,
                                 "repo": key, "file_state": state})
    for key in sorted(set(states) - roster):
        findings.append({"kind": "handback_absent_from_tracker", "repo": key})
    for key in sorted(roster - set(active)):
        findings.append({"kind": "outside_supplied_inventory", "repo": key})
    return {"tracker": tracker, "tracker_repositories": len(roster),
            "checked_by_issue": {n: sum(values == [True] for values in checklists[n].values()) for n in targets},
            "ready_handbacks": sum(values == ["ready"] for values in states.values()),
            "ready_in_tracker": sum(states.get(key) == ["ready"] for key in roster),
            "inventory_repositories": len(active), "inventory_only": sorted(set(active) - roster),
            "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ref", required=True, help="Local ref or commit identifying the default branch snapshot")
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--renames", type=Path)
    parser.add_argument("issues", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        require_no_lazy_fetch()
    except (OSError, GitPrerequisiteError):
        parser.exit(2, "Git 2.44 or newer is required: this audit runs git --no-lazy-fetch "
                       "so it never fetches missing objects, and the local git does not support it.\n")
    try:
        commit, policy, handbacks = load_snapshot(args.ref)
        inventory = json.loads(args.inventory.read_bytes())
        renames = json.loads(args.renames.read_bytes()) if args.renames else {}
        if not isinstance(inventory, list) or not isinstance(renames, dict):
            raise ValueError("Expected inventory array and renames object")
        issues = [json.loads(path.read_bytes()) for path in args.issues]
        report = reconcile(policy, handbacks, issues, inventory, renames)
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError, yaml.YAMLError) as exc:
        parser.exit(2, f"Invalid snapshot ({type(exc).__name__}): check the ref, issue exports, inventory and hand-back files.\n")
    report["commit"] = commit
    print(json.dumps(report, indent=2, sort_keys=True))
    return int(bool(report["findings"]))


if __name__ == "__main__":
    sys.exit(main())
