# Frozen dictionary & Knowledge-Base Single Source of Truth

The consolidated vocabulary, index, and roadmap of Pick Your AI. Future agents and tools resolve terms, repo locations, and milestones from this single source of truth.

| File | What |
|---|---|
| `upper.json` | Upper (merged) ontology: the 16 top classes (`upper.*`) from the org-wide vocabulary run (Knowledge-Base#5) |
| `terms.json` | Concepts (`term.<area>.<thing>`), seeded from the research#544 glossary v0.1 draft, same SKOS shape |
| `epics.json` | Tracker and epic issue numbers the handback workflow ticks |
| `../vocab/<repo>.yaml` | Each repo's hand-back: `local_docs` (local index, glossary, roadmap), structured `index`, `terms`, `roadmap`, `freeze_request`, `codeowners`, `llms`, and `agents_md` rollout status |

## Hierarchy (Bottom-Up → Consolidated SSoT → Org-Wide `AGENTS.md`)

1. **Per-repo foundation (bottom-up):** Each repository maintains its own local **Index**, **Glossary**, and **Roadmap** (`local_docs` in `vocab/<repo>.yaml`), owned by that repo's lead team via `CODEOWNERS`.
2. **Consolidation into `Knowledge-Base` (Single Source of Truth):** Each repo lead hands its local index, glossary terms, and roadmap back via `vocab/<repo>.yaml` (`handback: ready`). Once all repos are back, the Roadmap epic (#10) converges them into `Knowledge-Base` (consolidated org index, frozen `dictionary/terms.json` + `upper.json`, and consolidated org roadmap), protected by `dictionary-gate` CI and `CODEOWNERS`.
3. **Org-wide `AGENTS.md` propagation:** Once consolidated and frozen in `Knowledge-Base`, **every repository's `AGENTS.md` across the entire `Pick-Your-AI` organization** is updated (or created) to reference the `Knowledge-Base` Single Source of Truth (frozen dictionary, consolidated index & roadmap, and the repo's own `vocab/<repo>.yaml`), alongside `llms.txt` and the shared prompt-injection inoculation block (#11).

## Rules (enforced by `.github/workflows/dictionary-gate.yml`)

- IDs are unique, references (`broader`, `not_to_confuse_with`, `deprecated_by`) resolve.
- `status` is `draft`, `frozen` or `deprecated`. A **frozen** concept never changes and is never removed. To retire a
  meaning, set `status: deprecated` plus `deprecated_by: <new id>` and add the new concept. Nothing else may change.
- Labels are never identifiers: one word may label several concepts. The check reports such labels (and concepts
  not yet under an upper class) without failing.
- Hand-back files must name the lead, link the repo's hand-off issues, declare `local_docs` (`index`, `glossary`,
  `roadmap`) when marked `ready`, attach every term to an `upper.*` class, and record valid `roadmap` and
  `agents_md` metadata when present.

Run locally: `pip install pyyaml && python3 scripts/check_dictionary.py --base origin/main`

## Review index coverage

Run this read-only report from the repository root with `uv`, Python 3.11 or later and an authenticated GitHub CLI (`gh`) with access to public repositories.

```sh
uv run scripts/report_index_coverage.py
```

The report matches repository IDs from the public register to their original submission paths, including paths retained after a rename. It checks the default branch and each open Knowledge Base proposal independently. Never add their counts together.

To reproduce the [website comparison in #133](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/133), pin the source and baseline with full lowercase commit IDs. The optional `--pr` filter reads the current head of one open Knowledge Base PR. Check its printed revision before comparing results with an earlier run.

```sh
uv run scripts/report_index_coverage.py \
  --source 1422238606@09fa9429ea834ba7cff69d5f9f6e22a844d91194 \
  --receiving ead3791e22ce730290c30b6f020502c186b9ce38 --pr 54
```

| Finding | What to check |
| --- | --- |
| An existing source link has no individual entry | Check the listed Knowledge Base proposals and any parent directory entry before adding a row. |
| A declared path or source link is missing from the tree | Check the listed source PRs. If none restores the path, correct the declaration or source link. |
| A result or additional matches are unknown | Check GitHub access, the pinned revision, unsupported Markdown and duplicate YAML keys. An incomplete read cannot rule out an existing fix. |

Counts cover literal repository-relative Markdown links in single-link bullets and the first column of tables headed `Path`, `Source`, `Definition source` or `Location`. The report removes fragments, deduplicates paths and recognizes directories. Review grouped links, navigation and unlinked file lists separately. They fall outside the individual link count.

A matching PR indicates proposed work. Check its current review and merge status before relying on it. GitHub's review decision applies to the inspected Knowledge Base PR head. YAML readiness and freeze requests are separate decisions. Run the report again after corrections. It is advisory and leaves `dictionary-gate` and merge requirements unchanged.

## Flow

1. Each repo has hand-off issues linked from the matching epics here (#6 index, #7 glossary, #8 CODEOWNERS, #9 dictionary, #11 llms.txt + `AGENTS.md`, roadmap #10).
2. Each repo lead publishes/confirms their repo's local **index**, **glossary**, and **roadmap**, fills `vocab/<repo>.yaml` from `vocab/_template.yaml`, and opens a PR.
3. Merging it with `handback: ready` checks the ball back: the handback workflow ticks the repo on the tracker and epics.

### Hand-back paths, renames and private repositories

- Every `vocab/<file>.yaml` needs a line for that exact path in `.github/CODEOWNERS` that names its lead, and a checklist row with the same name on the tracker and epics. `dictionary-gate` fails a pull request whose hand-back path has no CODEOWNERS entry, so the file can't merge past its lead or miss its row silently.
- **A renamed repository keeps its original hand-back path and row.** GitHub redirects the old name, but CODEOWNERS and the tracker match literal file names. The organization's [repository lifecycle register](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/REPOSITORY_LIFECYCLE.md) maps each path to the immutable repository ID and reports a missing owner entry or row.
- **Alignment check** (`.github/workflows/handback-alignment.yml`, Knowledge-Base#75): compares each hand-back with its CODEOWNERS line, its rows on the tracker and every epic in `epics.json`, and the `local_docs` paths on the live repository's default branch. The repository is looked up under the hand-back's original name and its documents are read by immutable repository ID, so a renamed repository with its original paths passes; if the original name no longer resolves at all, the one repository named by the hand-back's `issues` links is used instead. Missing rows, missing CODEOWNERS entries and missing documents of a `ready` hand-back are errors; a duplicate row, a lead not named on its CODEOWNERS line and a missing document of a `draft` hand-back are warnings; a source it can't read is `UNKNOWN` and makes the run `INCONCLUSIVE` (a failed check, exit 3), never a pass. The workflow token reads public repositories only, so a private repository's documents read as `UNKNOWN`. The scheduled and manual runs on `main` use the optional `HANDBACK_READ_TOKEN` secret if an owner sets one (read-only, limited to those repositories); pull requests never get it, and a source a pull request can't read fails it only for hand-backs it changes. Each finding names the YAML field or the issue and row to correct, and a re-run confirms the fix. Pull requests check the hand-backs they change; the weekly and manual runs check all of them. Run locally: `GH_TOKEN=$(gh auth token) python3 scripts/check_handback_alignment.py [vocab/<file>.yaml ...]`. The handback workflow also refuses to tick a key that has more than one row on an issue. Term conflicts and freeze decisions still go through vocabulary review.
- **New repositories:** add the CODEOWNERS line and the tracker and epic rows in the same pull request as the first hand-back. Private repositories that are not already listed here don't hand back in this public repository. They use the private route recorded in the lifecycle register.
4. Once all repos are back, the Roadmap epic (#10) converges the hand-backs into the consolidated `Knowledge-Base` Single Source of Truth and freezes dictionary v1.0; from then on `dictionary-gate` keeps frozen concepts immutable.
5. Post-consolidation, every repository's `AGENTS.md` across the entire organization is updated to reference the consolidated `Knowledge-Base` Single Source of Truth (`agents_md.references_kb_ssot: true`).

Licence: CC0-1.0.
