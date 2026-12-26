#!/usr/bin/env python3
"""Gate for the Pick Your AI dictionary (Knowledge-Base).

Checks
  1. dictionary/upper.json and dictionary/terms.json: shape, unique IDs, references resolve,
     and replacement chains have no cycles.
  2. vocab/<repo>.yaml hand-back files: shape, required issue links, attachments resolve, and a
     CODEOWNERS entry for the exact path that names the file's lead (so a renamed or new hand-back
     path cannot merge without its lead's review or miss its tracker row silently).
  3. Freeze (with --base <git ref>): a concept that is `frozen` on the base branch may not be removed or
     changed. The only allowed change is `frozen` -> `deprecated` with `deprecated_by` pointing at a live concept.

Reports (never fails): concepts with no `broader`, labels that map to more than one concept, and bare
labels that are listed ambiguous common words (dictionary/ambiguous_labels.json).

Usage: python3 scripts/check_dictionary.py [--base origin/main]
Exit 0 = pass, 1 = errors.
"""
import argparse
import ipaddress
import json
import re
import subprocess
import sys
from collections import defaultdict
from graphlib import CycleError, TopologicalSorter
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

try:
    import idna
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("PyYAML and idna are required: pip install pyyaml idna")

ROOT = Path(__file__).resolve().parent.parent
UPPER = "dictionary/upper.json"
TERMS = "dictionary/terms.json"
ID_TERM = re.compile(r"^term\.[a-z0-9_]+(\.[a-z0-9_]+)+$")
ID_UPPER = re.compile(r"^upper\.[A-Z][A-Za-z]+$")
STATUSES = {"draft", "frozen", "deprecated"}
REQUIRED = ("id", "pref_label", "definition", "status")
SECTIONS = ("index", "glossary", "codeowners", "dictionary", "llms")
LOCAL_DOCS = ("index", "glossary", "roadmap")
ROADMAP_STATUSES = {"planned", "in_progress", "done"}
HANDBACK = {"draft", "ready"}

errors, notes = [], []


def err(msg):
    errors.append(msg)


def load_json_text(text, where):
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        err(f"{where}: invalid JSON: {e}")
        return {"concepts": []}


def load_head(path):
    p = ROOT / path
    if not p.exists():
        err(f"{path}: missing")
        return {"concepts": []}
    return load_json_text(p.read_text(encoding="utf-8"), path)


def base_paths(ref):
    # Only a successful listing can establish that a dictionary file is new.
    r = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", ref, "--", UPPER, TERMS],
                       capture_output=True, text=True)
    if r.returncode != 0:
        err(f"FREEZE: cannot read base {ref!r}. Check the ref and fetch it if needed.")
        return set()
    return set(r.stdout.splitlines())


def load_base(ref, path):
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:{path}"], capture_output=True, text=True)
    if r.returncode != 0:
        err(f"FREEZE: cannot read {ref}:{path}")
        return {"concepts": []}
    return load_json_text(r.stdout, f"{ref}:{path}")


def check_concepts(doc, path, id_re):
    seen = {}
    for i, c in enumerate(doc.get("concepts", [])):
        where = f"{path}[{i}]"
        for k in REQUIRED:
            if not c.get(k):
                err(f"{where}: missing {k}")
        cid = c.get("id", "")
        if cid and not id_re.match(cid):
            err(f"{where}: bad id {cid!r}")
        if cid in seen:
            err(f"{where}: duplicate id {cid}")
        seen[cid] = c
        if c.get("status") and c["status"] not in STATUSES:
            err(f"{where}: status must be one of {sorted(STATUSES)}")
        if c.get("status") == "deprecated" and not c.get("deprecated_by"):
            err(f"{where}: deprecated concept needs deprecated_by")
    return seen


def check_refs(all_ids, concepts, path):
    for cid, c in concepts.items():
        for key in ("not_to_confuse_with", "broader"):
            vals = c.get(key) or []
            vals = [vals] if isinstance(vals, str) else vals
            for v in vals:
                if v not in all_ids:
                    err(f"{path} {cid}: {key} -> unknown {v}")
        d = c.get("deprecated_by")
        if d and d not in all_ids:
            err(f"{path} {cid}: deprecated_by -> unknown {d}")


def check_deprecation_cycles(concepts):
    # A replacement can itself be retired later, but the chain must end.
    replacements = TopologicalSorter()
    for cid, concept in concepts.items():
        if concept.get("status") == "deprecated" and concept.get("deprecated_by"):
            replacements.add(concept["deprecated_by"], cid)
    try:
        replacements.prepare()
    except CycleError as e:
        err("deprecated_by cycle: " + " -> ".join(e.args[1]))


def is_repo_relative_path(val):
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s or "\x00" in s or "://" in s or "\\" in s or s.startswith("/"):
        return False
    if re.match(r"^[A-Za-z]:", s):
        return False
    parts = PurePosixPath(s).parts
    if not parts or parts == (".",) or ".." in parts:
        return False
    return True


def check_freeze(ref, path, head):
    base = load_base(ref, path)
    for c in base.get("concepts", []):
        st = c.get("status")
        if st not in ("frozen", "deprecated"):
            continue
        cid = c["id"]
        h = head.get(cid)
        if st == "deprecated":
            if h is None:
                err(f"FREEZE {path} {cid}: deprecated concept removed (history is immutable)")
            elif h != c:
                changed = sorted(k for k in set(c) | set(h) if c.get(k) != h.get(k))
                err(f"FREEZE {path} {cid}: deprecated concept changed ({', '.join(changed)})")
            continue
        if h is None:
            err(f"FREEZE {path} {cid}: frozen concept removed (deprecate it instead)")
            continue
        if h.get("status") == "frozen":
            if h != c:
                changed = sorted(k for k in set(c) | set(h) if c.get(k) != h.get(k))
                err(f"FREEZE {path} {cid}: frozen concept changed ({', '.join(changed)})")
        elif h.get("status") == "deprecated":
            rest_h = {k: v for k, v in h.items() if k not in ("status", "deprecated_by")}
            rest_c = {k: v for k, v in c.items() if k not in ("status", "deprecated_by")}
            if rest_h != rest_c:
                err(f"FREEZE {path} {cid}: deprecation may only set status and deprecated_by")
        else:
            err(f"FREEZE {path} {cid}: frozen concept moved back to {h.get('status')}")


def codeowners_paths():
    """Map /vocab/<file>.yaml -> owners from .github/CODEOWNERS; None when there is no file."""
    path = ROOT / ".github" / "CODEOWNERS"
    if not path.exists():
        return None
    owners = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("#", 1)[0].split()
        if len(parts) >= 2 and parts[0].startswith("/vocab/"):
            owners[parts[0][1:]] = parts[1:]
    return owners


LLMS_BOOLS = ("publishes_agent_readable", "inoculation_adopted")
LLMS_LISTS = ("skills_reading_untrusted_text", "fixture_candidates")
URI_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:")
INVALID_URL_CHAR = re.compile(r"""[\s\\<>"`{}|^\x00-\x1f\x7f-\x9f]|%(?![0-9A-Fa-f]{2})""")
HTTPS_AUTHORITY = re.compile(r"(?:[^@\[\]]*@)?(?P<host>\[[0-9A-Fa-f:.]+\]|[^:@\[\]]+)(?::[0-9]*)?")


def is_https_url(value):
    if INVALID_URL_CHAR.search(value):
        return False
    try:
        url = urlsplit(value)
        if url.scheme != "https":
            return False
        authority = HTTPS_AUTHORITY.fullmatch(url.netloc)
        if not authority or any(re.search(r"[\[\]#]", part) for part in (url.path, url.query, url.fragment)):
            return False
        url.port  # Checks the port range.
        host = authority["host"]
        if host.startswith("["):
            return True  # urlsplit checked the IPv6 address, and the pattern excludes scope identifiers.
        host = unquote(host, errors="strict")
        host = idna.uts46_remap(host, std3_rules=True).removesuffix(".")
        # Browsers interpret a final decimal or hexadecimal label as an IPv4 candidate.
        if re.fullmatch(r"[0-9]+|0x[0-9a-f]*", host.rsplit(".", 1)[-1]):
            ipaddress.IPv4Address(host)
            return True
        # Validate internationalized labels even when they are already in ASCII.
        labels = [
            idna.alabel(label).decode("ascii")
            if label.startswith("xn--") or not label.isascii() else label
            for label in host.split(".")
        ]
        return len(".".join(labels)) <= 253 and all(
            re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label)
            for label in labels
        )
    except (ValueError, UnicodeError):
        return False


def is_llms_txt_location(value):
    if URI_SCHEME.match(value):
        return is_https_url(value)
    return is_repo_relative_path(value)


def check_llms(where, llms):
    """Shape of the `llms` block (llms.txt + prompt-injection inoculation, data-quality#9, epic #11)."""
    if not isinstance(llms, dict):
        err(f"{where}: llms must be a mapping")
        return
    for k in LLMS_BOOLS:
        if k in llms and not isinstance(llms[k], bool):
            err(f"{where}: llms.{k} must be boolean")
    txt = llms.get("llms_txt", "")
    location = txt.strip() if isinstance(txt, str) else None
    if location is None:
        err(f"{where}: llms.llms_txt must be a repo-relative path or https:// URL string")
    elif location and not is_llms_txt_location(location):
        err(f"{where}: llms.llms_txt must be a clean repo-relative path or https:// URL (got {txt!r})")
    for k in LLMS_LISTS:
        if k not in llms:
            continue
        vals = llms[k]
        if not isinstance(vals, list):
            err(f"{where}: llms.{k} must be a list")
            continue
        for i, item in enumerate(vals):
            if not isinstance(item, str) or not item.strip():
                err(f"{where}: llms.{k}[{i}] must be a non-empty string")
    if llms.get("publishes_agent_readable") is True and location == "":
        notes.append(f"NOTE {where}: llms.publishes_agent_readable is true but llms.llms_txt is empty; plan its llms.txt")


def check_vocab(all_ids):
    files = sorted(p for p in (ROOT / "vocab").glob("*.yaml") if not p.name.startswith("_"))
    owners = codeowners_paths()
    for p in files:
        where = f"vocab/{p.name}"
        try:
            v = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            err(f"{where}: invalid YAML: {e}")
            continue
        if v.get("repo") != p.stem:
            err(f"{where}: repo must equal the file name ({p.stem})")
        if not v.get("lead"):
            err(f"{where}: lead is required (@user or @Pick-Your-AI/team)")
        elif owners is not None:
            line = owners.get(where)
            if line is None:
                err(f"{where}: no CODEOWNERS entry for this path. Add `/{where}` with its lead to .github/CODEOWNERS "
                    "and a checklist row to the tracker. A renamed repository keeps its original hand-back path.")
            elif not any(owner in line for owner in re.findall(r"@[A-Za-z0-9-]+(?:/[A-Za-z0-9-]+)?", str(v["lead"]))):
                notes.append(f"NOTE {where}: lead {v['lead']} is not named on its CODEOWNERS line; confirm the review route")
        if v.get("handback") not in HANDBACK:
            err(f"{where}: handback must be one of {sorted(HANDBACK)}")
        issues = v.get("issues") or {}
        for s in SECTIONS:
            if not str(issues.get(s, "")).startswith("https://github.com/Pick-Your-AI/"):
                err(f"{where}: issues.{s} must link the repo's {s} issue")
        for i, t in enumerate(v.get("terms") or []):
            tw = f"{where} terms[{i}]"
            tid = t.get("id", "")
            if not ID_TERM.match(tid):
                err(f"{tw}: bad id {tid!r}")
            if t.get("upper") not in all_ids or not str(t.get("upper", "")).startswith("upper."):
                err(f"{tw}: upper must be an upper.* ID from dictionary/upper.json")
            for k in ("label", "definition", "cite"):
                if not t.get(k):
                    err(f"{tw}: missing {k}")
        for i, e in enumerate(v.get("index") or []):
            if not e.get("path") or not e.get("what"):
                err(f"{where} index[{i}]: needs path and what")
        local_docs = v.get("local_docs")
        if local_docs is not None:
            if not isinstance(local_docs, dict):
                err(f"{where}: local_docs must be a mapping with keys {LOCAL_DOCS}")
            else:
                for k in LOCAL_DOCS:
                    if k in local_docs:
                        val = local_docs[k]
                        if not isinstance(val, str):
                            err(f"{where}: local_docs.{k} must be a repo-relative path string")
                        elif val.strip() and not is_repo_relative_path(val):
                            err(f"{where}: local_docs.{k} must be a clean repo-relative path (got {val!r})")
        if v.get("handback") == "ready":
            ld = local_docs if isinstance(local_docs, dict) else {}
            missing_docs = [k for k in LOCAL_DOCS if not str(ld.get(k, "")).strip()]
            if missing_docs:
                err(f"{where}: handback ready requires local_docs entries for {', '.join(missing_docs)}")
        for i, m in enumerate(v.get("roadmap") or []):
            mw = f"{where} roadmap[{i}]"
            if not isinstance(m, dict) or not m.get("milestone"):
                err(f"{mw}: needs milestone")
                continue
            st = m.get("status")
            if st and st not in ROADMAP_STATUSES:
                err(f"{mw}: status must be one of {sorted(ROADMAP_STATUSES)}")
        if "llms" in v:
            check_llms(where, v["llms"])
        agents_md = v.get("agents_md")
        if agents_md is not None:
            if not isinstance(agents_md, dict):
                err(f"{where}: agents_md must be a mapping")
            else:
                ap = agents_md.get("path", "")
                if not is_repo_relative_path(ap):
                    err(f"{where}: agents_md.path must be a clean repo-relative path (got {ap!r})")
                for bk in ("references_kb_ssot", "inoculation_adopted"):
                    if bk in agents_md and not isinstance(agents_md[bk], bool):
                        err(f"{where}: agents_md.{bk} must be boolean")
        if v.get("handback") == "ready" and not (v.get("terms") or v.get("index")):
            err(f"{where}: handback ready but no terms or index entries")
    return files


def report(concepts):
    labels = defaultdict(set)
    for cid, c in concepts.items():
        for lab in [c.get("pref_label", "")] + list(c.get("alt_labels") or []):
            if lab:
                labels[lab.lower()].add(cid)
    amb = {k: v for k, v in labels.items() if len(v) > 1}
    unattached = [cid for cid, c in concepts.items() if cid.startswith("term.") and not c.get("broader")]
    notes.append(f"labels mapping to more than one concept: {len(amb)}")
    for k in sorted(amb):
        notes.append(f"  {k!r}: {', '.join(sorted(amb[k]))}")
    notes.append(f"term.* concepts with no broader (not yet under an upper class): {len(unattached)}")


AMBIGUOUS = "dictionary/ambiguous_labels.json"


def report_ambiguous(concepts):
    """Report (never fail) concepts whose bare pref/alt label is a listed ambiguous common word."""
    path = ROOT / AMBIGUOUS
    if not path.exists():
        return
    try:
        registry = json.loads(path.read_text(encoding="utf-8"))
        labels = registry.get("labels") if isinstance(registry, dict) else None
        if not isinstance(labels, dict):
            raise ValueError("labels must be a mapping")
        listed = {k.strip().lower() for k in labels}
    except (json.JSONDecodeError, ValueError) as e:
        notes.append(f"{AMBIGUOUS}: report unavailable: {e}")
        return
    hits = []
    for cid, c in concepts.items():
        for lab in [c.get("pref_label", "")] + list(c.get("alt_labels") or []):
            if isinstance(lab, str) and lab.strip().lower() in listed:
                hits.append(f"  {lab.strip().lower()!r}: {TERMS} {cid}")
    for p in sorted((ROOT / "vocab").glob("*.yaml")):
        if p.name.startswith("_"):
            continue
        try:
            v = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError:
            continue  # check_vocab already reports invalid YAML
        for t in v.get("terms") or []:
            if not isinstance(t, dict):
                continue
            alt = t.get("alt_labels") or []
            if isinstance(alt, str):
                alt = [alt]
            elif not isinstance(alt, list):
                alt = []
            for lab in [t.get("label", "")] + alt:
                if isinstance(lab, str) and lab.strip().lower() in listed:
                    hits.append(f"  {lab.strip().lower()!r}: vocab/{p.name} {t.get('id')}")
    notes.append(f"ambiguous common words used as a bare label ({AMBIGUOUS}; report only): {len(hits)}")
    notes.extend(sorted(hits))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", help="git ref of the target branch, enables the freeze check")
    a = ap.parse_args()
    up = check_concepts(load_head(UPPER), UPPER, ID_UPPER)
    te = check_concepts(load_head(TERMS), TERMS, ID_TERM)
    concepts = {**up, **te}
    all_ids = set(concepts)
    check_refs(all_ids, up, UPPER)
    check_refs(all_ids, te, TERMS)
    check_deprecation_cycles(concepts)
    files = check_vocab(all_ids)
    if a.base is not None:
        paths = base_paths(a.base)
        for path, head in ((UPPER, up), (TERMS, te)):
            if path in paths:
                check_freeze(a.base, path, head)
    report(concepts)
    report_ambiguous(te)
    frozen = sum(1 for c in concepts.values() if c.get("status") == "frozen")
    print(f"upper: {len(up)}  terms: {len(te)}  frozen: {frozen}  vocab files: {len(files)}")
    for n in notes:
        print(n)
    for e in errors:
        print(f"ERROR {e}")
    print("FAIL" if errors else "PASS")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
