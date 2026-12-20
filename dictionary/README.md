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

From the repository root, run the read-only report to compare public repositories' source indexes with their hand-backs and open proposals. You need Python 3.11 or later, `uv` and an authenticated `gh` CLI with access to public GitHub.

```sh
uv run scripts/report_index_coverage.py
```

The report uses the public register's repository IDs and original submission paths, including names retained after a rename. It pins the source and receiving revisions and compares each receiving revision separately. Use `--source ID@SHA` and `--receiving SHA` with full 40-character lowercase commit IDs. Use `--pr NUMBER` to limit the comparison to the baseline and one open Knowledge Base proposal. The proposal uses its live head. For example, to check the [website sample in #133](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/133) while #54 is open, run

```sh
uv run scripts/report_index_coverage.py \
  --source 1422238606@09fa9429ea834ba7cff69d5f9f6e22a844d91194 \
  --receiving ead3791e22ce730290c30b6f020502c186b9ce38 --pr 54
```

The report lists covered paths, declared paths missing from the source tree, existing source links without individual hand-back entries and source links missing from the tree. It shows matching open PRs where available. Check GitHub's review decision for the inspected head separately from YAML readiness. Do not add findings from different receiving revisions together.

The comparison supports literal repository-relative links in single-link bullets and in the first column of tables headed `Path`, `Source`, `Definition source` or `Location`. It removes fragments, deduplicates paths and recognizes directories. Review grouped and navigation links separately. They are excluded from the count. An individual file under a listed directory may already be covered by that grouping. Unsupported formats and incomplete reads yield `unknown` for affected results.

To clear a missing entry, add an individual `index` entry to the hand-back or correct the source index link. To clear a broken declaration, correct the hand-back path or restore the source path. Re-run the report against the updated revisions.

This report is advisory and does not change files or block merges. `dictionary-gate` continues to validate dictionary and hand-back rules, but does not compare source index links with hand-back entries.

## Flow

1. Each repo has hand-off issues linked from the matching epics here (#6 index, #7 glossary, #8 CODEOWNERS, #9 dictionary, #11 llms.txt + `AGENTS.md`, roadmap #10).
2. Each repo lead publishes/confirms their repo's local **index**, **glossary**, and **roadmap**, fills `vocab/<repo>.yaml` from `vocab/_template.yaml`, and opens a PR.
3. Merging it with `handback: ready` checks the ball back: the handback workflow ticks the repo on the tracker and epics.

### Hand-back paths, renames and private repositories

- Every `vocab/<file>.yaml` needs a line for that exact path in `.github/CODEOWNERS` that names its lead, and a checklist row with the same name on the tracker and epics. `dictionary-gate` fails a pull request whose hand-back path has no CODEOWNERS entry, so the file can't merge past its lead or miss its row silently.
- **A renamed repository keeps its original hand-back path and row.** GitHub redirects the old name, but CODEOWNERS and the tracker match literal file names. The organization's [repository lifecycle register](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/REPOSITORY_LIFECYCLE.md) maps each path to the immutable repository ID and reports a missing owner entry or row.
- **New repositories:** add the CODEOWNERS line and the tracker and epic rows in the same pull request as the first hand-back. Private repositories that are not already listed here don't hand back in this public repository. They use the private route recorded in the lifecycle register.
4. Once all repos are back, the Roadmap epic (#10) converges the hand-backs into the consolidated `Knowledge-Base` Single Source of Truth and freezes dictionary v1.0; from then on `dictionary-gate` keeps frozen concepts immutable.
5. Post-consolidation, every repository's `AGENTS.md` across the entire organization is updated to reference the consolidated `Knowledge-Base` Single Source of Truth (`agents_md.references_kb_ssot: true`).

Licence: CC0-1.0.
