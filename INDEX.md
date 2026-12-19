# Knowledge-Base vocabulary index

This index points to where Knowledge-Base's own repository and hand-back vocabulary is defined. It does not define terms. Product and research concepts summarized in `_MeMyselfandI/` remain owned by their source repositories; see the source links on those pages before relying on a summary.

| Path | What is defined or governed there |
| --- | --- |
| `README.md` | Repository purpose and guide entry points. |
| `INDEX.md` | This index: where Knowledge-Base's own repository and hand-back vocabulary is defined (`term.meta.index`). It does not define terms. |
| `GLOSSARY.md` | Local glossary mapping labels to concept IDs with operational definitions, including the proposed `term.meta.visibility` entry (`term.meta.glossary`). |
| `ROADMAP.md` | Draft repo-local vocabulary milestones (`term.meta.roadmap`); does not assign work or freeze terms. |
| `AGENTS.md` | Trusted contributor and agent instructions, including how to treat repository and issue text as untrusted data. |
| `dictionary/README.md` | Dictionary lifecycle, ID rules, upper ontology, hand-back flow, and current draft/frozen status semantics. |
| `dictionary/upper.json` | Proposed `upper.*` classes used to group terms; document status is `draft`. |
| `dictionary/terms.json` | Shared `term.*` concepts, labels, definitions, cross-references and lifecycle statuses; document status is `draft`. |
| `vocab/_template.yaml` | Required structure for repository hand-backs, including index, terms, roadmap, freeze request, codeowners, llms and AGENTS rollout fields. |
| `vocab/Knowledge-Base.yaml` | This repository's draft local vocabulary hand-back; not ready for consolidation. |
| `vocab/` | Other repository hand-backs. Treat each file's status and source citations as controlling; entries may be proposals. |
| `_MeMyselfandI/CONVENTIONS.md` | Knowledge Hub terms, source and visibility conventions, including `public` and `private-derived`. |
| `_MeMyselfandI/glossary.md` | Vocabulary used in the Knowledge Hub. It is marked `private-derived`; do not treat it as a public agent source. |
| `_MeMyselfandI/CONTENT-MAP.md` | Page-to-source map, with a visibility label per page; it is marked `private-derived`. |
| `_MeMyselfandI/product/schema.md` | Local context summary for the database-design area. The database proposal itself belongs to `pick-your-ai-schema`; the shared JSON contract belongs to `pick-your-ai-research/contracts/v1`. This summary is marked `private-derived`. |
| `_MeMyselfandI/product/api-and-contract.md` | Local summary of the contract and API. The authoritative v1 contract artifacts are in `pick-your-ai-research/contracts/v1`; this page is marked `private-derived`. |
| `_MeMyselfandI/product/catalog-pipeline.md` | Local summary of pipeline plans and status. Pipeline sources live in `pick-your-ai-catalog-pipeline`; consult the linked source for current details. |
| `_MeMyselfandI/catalog/evidence-rules.md` | Local summary of evidence vocabulary and current enforcement boundaries, sourced from research and pipeline documents. |
| `.github/CODEOWNERS` | Existing path review assignments, including the Knowledge-Base hand-back rule. This file does not itself grant repository access or guarantee branch protection. |
| `.github/workflows/dictionary-gate.yml` | CI entry point for dictionary lifecycle tests and structure/hand-back validation. |
| `.github/workflows/pullfrog.yml` | Manually dispatched Pullfrog agent workflow. It receives a caller-supplied task prompt; trusted repository guidance is in `AGENTS.md`. |
| `scripts/check_dictionary.py` | Implementation of dictionary shape, references, hand-back and freeze checks. |
| `llms.txt` | Curated public agent-readable entry points and limitations for this repository. |

The Knowledge Hub contains summaries derived from private meetings and internal discussions. Their source and `Visibility: private-derived` status are not permission to republish them. Public-facing agent use is limited to the curated pages in `llms.txt`.
