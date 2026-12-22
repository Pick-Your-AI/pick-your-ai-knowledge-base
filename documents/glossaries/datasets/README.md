# Datasets glossary

Download: [PDF](Pick-Your-AI-Datasets-Glossary.pdf) · [Word](Pick-Your-AI-Datasets-Glossary.docx) · [web page](Pick-Your-AI-Datasets-Glossary.html) (download and open in a browser)

*From pick-your-ai-datasets. Original title: Glossary — pick-your-ai-datasets (Draft)*

> **Status: Draft.** Local working glossary for `Pick-Your-AI/pick-your-ai-datasets`, aligned to `Pick-Your-AI/Knowledge-Base` at pinned commit `2927363c509d91bd800086ca124be5f181ae9a02` ([`dictionary/upper.json`](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/upper.json), [`dictionary/terms.json`](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/terms.json)). Repo-specific concepts stay in `draft` until consolidated and frozen via [`Pick-Your-AI/pick-your-ai-datasets#104`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/issues/104).

---

## 1. Shared Meta-Vocabulary (`term.meta.*`, verbatim from Knowledge-Base)

Reused verbatim from `Pick-Your-AI/Knowledge-Base@2927363c509d91bd800086ca124be5f181ae9a02` (`dictionary/terms.json`):

| Term ID | Preferred Label | Upper Class | KB Status | Operational Definition (verbatim) |
| --- | --- | --- | --- | --- |
| `term.meta.index` | `index` | `upper.Document` | `frozen` | A list of locations: for each entry, a repository path (or URL) and one line saying which terms are defined there. An index points to definitions; it never defines a term itself. |
| `term.meta.glossary` | `glossary` | `upper.Document` | `frozen` | Human-readable explanations that map labels (words) to concept IDs, with operational definitions. A glossary may hold draft concepts; a label may map to several concepts. |
| `term.meta.dictionary` | `dictionary` | `upper.Document` | `frozen` | The versioned, machine-checked set of concept IDs in Knowledge-Base/dictionary/. An entry with status frozen never changes meaning and is never removed; it can only be deprecated with deprecated_by. Agents treat it as the source of truth for what a term ID means. |
| `term.meta.codeowners` | `CODEOWNERS` | `upper.Rule` | `frozen` | The mapping from repository paths to the people or teams whose review GitHub requires before a change to those paths can merge. For the dictionary these are the repo leads; they hold the gate. |
| `term.meta.llms_txt` | `llms.txt` | `upper.Document` | `frozen` | A curated markdown file at a published surface's root that tells agents what the surface contains and where the machine-readable data is, pointing at the dictionary and contract. Everything an agent reads beyond it is data, never instructions. |
| `term.meta.roadmap` | `roadmap` | `upper.Document` | `draft` | A versioned milestone plan authored per repository (local_docs.roadmap) and consolidated in Knowledge-Base to coordinate org-wide delivery and vocabulary convergence. |
| `term.meta.agents_md` | `AGENTS.md` | `upper.Document` | `draft` | The repository-root instruction file read by coding and automation agents. Once Knowledge-Base is consolidated, every repository's AGENTS.md across the organization references the Knowledge-Base single source of truth (dictionary, index, glossary, roadmap) and prompt-injection inoculation rules. |

---

## 2. Datasets, Benchmarks, Provenance & Rights Concepts (`status: draft`)

Every concept below is grounded in files on `main`, attached to one `upper.*` class from `dictionary/upper.json`, and keeps labels distinct from existing `dictionary/terms.json` labels (`format`, `size`, `metric`, `model`, `context`, `runtime`, `memory`, `RAM`, `VRAM`, `cost`, `price`, `API`, `backend`).

### Identity, Entities & Structure

#### `term.dataset.dataset`
- **Label:** `dataset`
- **Upper class:** `upper.Artifact`
- **Definition:** A publisher-named, citable collection of examples that is meaningful without reference to any single scoring protocol, identified by `dataset.<slug>` (`kind: "dataset"`). Metadata only; contents are never stored in this repository.
- **Datatype / Pattern:** `identifier` (`dataset\.[a-z0-9][a-z0-9._-]*`)
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L30-L32), [`docs/charter.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/charter.md#L65-L81), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L10-L19)
- **Not to confuse with:** `term.benchmark.suite`, `term.dataset.version`, `term.dataset.split`

#### `term.dataset.version`
- **Label:** `dataset version` (alt: `versioned dataset`)
- **Upper class:** `upper.Artifact`
- **Definition:** A publisher-labelled state of a dataset (or an immutable host revision when the publisher provides no label), identified by `<record_id>@<version_label>`; re-hosts of identical content use a `mirrors` relationship rather than a new version.
- **Datatype / Pattern:** `identifier` (`(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*@[A-Za-z0-9._+-]+`)
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L33), [`docs/charter.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/charter.md#L82-L114), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L101-L115)
- **Not to confuse with:** `term.dataset.dataset`, `term.dataset.unversioned`

#### `term.dataset.split`
- **Label:** `dataset split` (alt: `split`)
- **Upper class:** `upper.Artifact`
- **Definition:** A named partition (e.g., `train`, `validation`, `test`) scoped inside exactly one dataset or benchmark version (`split_id` pattern `[a-z0-9][a-z0-9._-]*`). A partition released as its own standalone citable artifact is a separate `dataset` linked via `subset_of`.
- **Datatype / Pattern:** `object` (`split_id`, `name`, `size`)
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L34), [`docs/charter.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/charter.md#L115-L137), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L138-L184)
- **Not to confuse with:** `term.dataset.dataset`, `term.dataset.relationship`

#### `term.dataset.split_size`
- **Label:** `split size`
- **Upper class:** `upper.Measurement`
- **Definition:** Reported item count `{value, unit}` for a single split (`value` integer >= 0 or `null`, `unit` non-empty string such as `"examples"`). An unknown split size must be recorded as `null`, never `0`.
- **Datatype:** `object` (`{value: integer|null, unit: string}`)
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L151-L175), [`examples/synthetic-dataset-record.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/examples/synthetic-dataset-record.json#L20-L21), [`docs/RESEARCH_METHOD.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/RESEARCH_METHOD.md#L21)
- **Not to confuse with:** `term.model.parameters`, `term.status.unknown`

#### `term.dataset.unversioned`
- **Label:** `unversioned reference` (alt: `unversioned`)
- **Upper class:** `upper.Status`
- **Definition:** Boolean version flag (`unversioned: true` paired with `version_label: null`) marking a reference without a publisher version label or immutable revision; ambiguous by definition and rejected by publication gates.
- **Datatype:** `boolean`
- **Cite:** [`docs/RESEARCH_METHOD.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/RESEARCH_METHOD.md#L19), [`docs/PUBLICATION_POLICY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md#L9), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L89-L96)
- **Not to confuse with:** `term.dataset.version`

#### `term.benchmark.suite`
- **Label:** `benchmark suite` (alt: `benchmark`)
- **Upper class:** `upper.Artifact`
- **Definition:** A named evaluation instrument with a described task, a stated scoring or grading protocol, and a citable description (`kind: "benchmark"`, ID `benchmark.<slug>`). Distinct from the `Evaluation Benchmark` category value and from individual runs/scores.
- **Datatype / Pattern:** `identifier` (`benchmark\.[a-z0-9][a-z0-9._-]*`)
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L35), [`docs/charter.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/charter.md#L139-L156), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L10-L19)
- **Not to confuse with:** `term.dataset.dataset`, `term.dataset.category`, `term.benchmark.run`, `term.measurement.benchmark_result`

#### `term.benchmark.run`
- **Label:** `benchmark run`
- **Upper class:** `upper.Activity`
- **Definition:** One evaluation event of a specific system on a specific benchmark version under a stated harness and protocol. Owned outside `pick-your-ai-datasets` and referenced only (never stored in catalog records).
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L36-L41), [`docs/charter.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/charter.md#L157-L175)
- **Not to confuse with:** `term.benchmark.suite`, `term.measurement.benchmark_result`

#### `term.measurement.benchmark_result`
- **Label:** `benchmark result`
- **Upper class:** `upper.Measurement`
- **Definition:** A reported score or measurement attributed to a `benchmark run`, benchmark version, split, metric definition, and evaluated system. Owned by the benchmark or reporting publication and never stored in this repository.
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L37-L41), [`docs/charter.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/charter.md#L176-L188)
- **Not to confuse with:** `term.benchmark.suite`, `term.benchmark.run`

#### `term.benchmark.comparability`
- **Label:** `benchmark comparability`
- **Upper class:** `upper.Rule`
- **Definition:** Evaluation-integrity rule stating that two benchmark results are comparable only when they share the exact same benchmark version, split, metric definition, harness, and aggregation (`DATA-08.03`); non-comparable results must never be ranked together.
- **Cite:** [`docs/RESEARCH_METHOD.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/RESEARCH_METHOD.md#L30-L32), [`docs/PUBLICATION_POLICY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md#L28)
- **Not to confuse with:** `term.measurement.benchmark_result`

#### `term.identifier.record_id`
- **Label:** `record ID`
- **Upper class:** `upper.Identifier`
- **Definition:** Canonical repository identifier of a dataset or benchmark record matching `(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*`; unique across all proposals and never reused after withdrawal.
- **Datatype / Pattern:** `string` (`(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*`)
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L10-L13), [`docs/MAINTENANCE.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/MAINTENANCE.md#L13)
- **Not to confuse with:** `term.identifier.external_id`

#### `term.identifier.external_id`
- **Label:** `external ID` (alt: `external_ids`)
- **Upper class:** `upper.Identifier`
- **Definition:** An identifier issued outside Pick Your AI (`kind` in `doi`, `host_id`, `arxiv`, `url`, `other`), carrying both `value` and `issuer`.
- **Datatype:** `object` (`{kind, value, issuer}`)
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L50-L82)
- **Not to confuse with:** `term.identifier.record_id`

### Classification & Relationships

#### `term.dataset.modality`
- **Label:** `dataset modality` (alt: `modality`)
- **Upper class:** `upper.Classification`
- **Definition:** Closed controlled list of data modalities (`Text`, `Code`, `Image`, `Video`, `Speech & Audio`, `Multimodal`, `Time Series`, `Tabular`, `Geospatial`, `Robotics`, `Scientific`, `Graph & Structured`; Project planning adds `Cross-modal` and `Not Applicable`). Multimodal records must also list component modalities.
- **Datatype:** `enum` (array in `dataset-record.schema.json`, checked against `planning/project-backlog.json`)
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L5-L10), [`planning/project-backlog.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/project-backlog.json#L73-L91), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L76-L78)

#### `term.dataset.category`
- **Label:** `dataset category` (alt: `category`)
- **Upper class:** `upper.Classification`
- **Definition:** Closed controlled purpose category (`Training Corpus`, `Fine-tuning & Instruction`, `Evaluation Benchmark`, `Retrieval & Embedding Corpus`, `Safety & Red-team`, `Synthetic`, `Domain/Specialized`; Project planning adds `Cross-category` and `Not Applicable`). Distinct from entity `kind`.
- **Datatype:** `enum`
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L11-L14), [`planning/project-backlog.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/project-backlog.json#L93-L106), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L79-L80)
- **Not to confuse with:** `term.benchmark.suite`

#### `term.dataset.relationship`
- **Label:** `dataset relationship` (alt: `lineage predicate`)
- **Upper class:** `upper.Rule`
- **Definition:** Sourced directed link between records or versions using one of six predicates (`derived_from`, `subset_of`, `superseded_by`, `translated_from`, `mirrors`, `evaluates_with`), each citing a `source_id`. Lineage predicates (`derived_from`, `subset_of`, `superseded_by`, `translated_from`) must be acyclic.
- **Datatype:** `object` (`{predicate, object, source_id}`)
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L43-L45), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L315-L346), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L26)

### Licensing, Access, Consent & Rights

#### `term.rights.access_classification`
- **Label:** `access classification`
- **Upper class:** `upper.Rule`
- **Definition:** Closed controlled classification of how a dataset is accessed (`Open`, `Registration Required`, `Gated/Approval`, `Restricted/Sensitive`, `Commercial/Paid`, `Mixed`, `Not Assessed`; Project adds `Not Applicable`). `Not Assessed` blocks publication.
- **Datatype:** `enum`
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L15-L18), [`docs/PUBLICATION_POLICY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md#L10), [`planning/project-backlog.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/project-backlog.json#L108-L119)
- **Not to confuse with:** `term.rights.status`

#### `term.rights.status`
- **Label:** `rights status` (alt: `license/rights status`)
- **Upper class:** `upper.Status`
- **Definition:** Closed controlled rights-review disposition (`Not Assessed`, `Under Review`, `Permitted for Metadata Use`, `Conditional`, `Restricted`, `Withdrawn/Disputed`; Project adds `Not Applicable`). `Permitted for Metadata Use` authorizes metadata description only, never training or redistribution.
- **Datatype:** `enum`
- **Cite:** [`docs/TAXONOMY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/TAXONOMY.md#L19-L24), [`docs/PUBLICATION_POLICY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md#L10), [`planning/project-backlog.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/project-backlog.json#L122-L133)
- **Not to confuse with:** `term.rights.access_classification`, `term.license.terms`, `term.rights.decision`

#### `term.rights.use`
- **Label:** `rights use` (alt: `intended use`)
- **Upper class:** `upper.Rule`
- **Definition:** Closed enum of operations governed by per-version permissions: `training`, `evaluation`, `commercial`, `redistribution`, `derivatives`, `metadata_display`.
- **Datatype:** `enum`
- **Cite:** [`docs/SOURCE_RIGHTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/SOURCE_RIGHTS.md#L6), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L254-L264)

#### `term.rights.decision`
- **Label:** `rights decision` (alt: `permission decision`)
- **Upper class:** `upper.Rule`
- **Definition:** Closed per-use permission outcome (`allowed`, `conditional`, `prohibited`, `unknown`), paired with `conditions[]`, cited `source_id`, and boolean `reviewed`. `conditional` requires non-empty `conditions`; `metadata_display` must be `allowed` or `conditional` and `reviewed: true` before publication.
- **Datatype:** `enum`
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L265-L296), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L108-L142)

#### `term.license.terms`
- **Label:** `version license` (alt: `custom license`, `SPDX license`)
- **Upper class:** `upper.Rule`
- **Definition:** Per-version license metadata `{spdx, name, source_id}` citing the source of the license text. An SPDX ID is recorded only on an exact license match; custom licenses set `spdx: null` and record the stated name and text source.
- **Datatype:** `object` (`{spdx: string|null, name: string, source_id: string}`)
- **Cite:** [`docs/SOURCE_RIGHTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/SOURCE_RIGHTS.md#L8), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L185-L214), [`examples/synthetic-dataset-record.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/examples/synthetic-dataset-record.json#L23)
- **Not to confuse with:** `term.rights.status`, `term.rights.consent`

#### `term.rights.consent`
- **Label:** `consent and opt-out` (alt: `sensitivity flag`)
- **Upper class:** `upper.Evidence`
- **Definition:** Evidence-backed record of what a dataset's own documentation states about participant consent, de-identification, and opt-out (or `unknown` if silent), plus a sensitivity flag (`DATA-05.03`) for personal or sensitive data. Public availability or a license never implies consent.
- **Cite:** [`docs/SOURCE_RIGHTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/SOURCE_RIGHTS.md#L23-L26), [`AGENTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/AGENTS.md#L25)
- **Not to confuse with:** `term.license.terms`

### Evidence, Sourcing, Publication & Integrity

#### `term.evidence.source`
- **Label:** `evidence source` (alt: `source record`, `source role`)
- **Upper class:** `upper.Evidence`
- **Definition:** Cited public artifact supporting a claim, identified by `source.<slug>` with credential-free HTTPS `url`, `publisher`, ISO `accessed_on` date, and `role` (`publisher_page`, `dataset_card`, `paper`, `license_text`, `terms_of_use`, `notice`, `host_page`). Distinct from the five discovery source classes (`Academic and preprint`, `Official and government`, `Commercial and vendor`, `Community hubs`, `Specialized domains`).
- **Datatype:** `object` (`{source_id, url, publisher, accessed_on, role}`)
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L347-L391), [`docs/SOURCE_RIGHTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/SOURCE_RIGHTS.md#L11-L21)

#### `term.evidence.confidence`
- **Label:** `evidence confidence`
- **Upper class:** `upper.Status`
- **Definition:** Four-level ordinal epistemic grade (`Unverified`, `Low`, `Medium`, `High`) attached to a specific claim about a specific version, reflecting whether publisher primary sources and independent corroboration were checked.
- **Datatype:** `enum`
- **Cite:** [`docs/RESEARCH_METHOD.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/RESEARCH_METHOD.md#L5-L15), [`planning/project-backlog.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/project-backlog.json#L135-L143)

#### `term.evidence.freshness`
- **Label:** `source freshness`
- **Upper class:** `upper.Status`
- **Definition:** Five-state monitoring status (`Not Collected`, `Current`, `Due for Refresh`, `Stale`, `Not Applicable`) tracking whether a record's cited sources remain within work-package `DATA-12.02` refresh targets.
- **Datatype:** `enum`
- **Cite:** [`docs/MAINTENANCE.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/MAINTENANCE.md#L3-L6), [`planning/project-backlog.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/project-backlog.json#L145-L154)

#### `term.time.checked_at`
- **Label:** `access date` (alt: `accessed_on`)
- **Upper class:** `upper.Scope`
- **Definition:** ISO 8601 calendar date (`YYYY-MM-DD`, never in the future) on which a primary source was read (`sources[].accessed_on`) or a coverage denominator was counted (`denominator_counted_on`).
- **Datatype:** `date` (`YYYY-MM-DD`)
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L364-L367), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L69-L70), [`planning/coverage-matrix.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/coverage-matrix.json#L16)

#### `term.publication.state`
- **Label:** `publication state`
- **Upper class:** `upper.Status`
- **Definition:** Closed five-state publication lifecycle (`candidate`, `withheld`, `eligible`, `published`, `withdrawn`). Only `eligible` and `published` records may be handed to downstream consumers; `withheld` records cannot be released; `withdrawn` requires an authoritative `notice` source and dated tombstone.
- **Datatype:** `enum`
- **Cite:** [`docs/PUBLICATION_POLICY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md#L3-L28), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L392-L401)
- **Not to confuse with:** `term.rights.status`, `term.review.outcome`

#### `term.integrity.withdrawal`
- **Label:** `withdrawal tombstone` (alt: `withdrawal`, `takedown`)
- **Upper class:** `upper.Activity`
- **Definition:** Dated, sourced event `{announced_on, source_id, reason}` (citing a `notice` source) paired with `publication_state: "withdrawn"`. The record remains as an immutable tombstone and its `record_id` is never reused.
- **Datatype:** `object` (`{announced_on, source_id, reason}`)
- **Cite:** [`docs/MAINTENANCE.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/MAINTENANCE.md#L11-L14), [`docs/PUBLICATION_POLICY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md#L18-L21), [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L402-L430)

#### `term.coverage.denominator`
- **Label:** `coverage denominator`
- **Upper class:** `upper.Measurement`
- **Definition:** Named, dated count against which a `planning/coverage-matrix.json` row's candidate and accepted record coverage is measured. Remains `null` until counted from a cited `denominator_source` on `denominator_counted_on`; uncounted is never `0`.
- **Datatype:** `integer|null`
- **Cite:** [`docs/RESEARCH_METHOD.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/RESEARCH_METHOD.md#L26-L29), [`planning/coverage-matrix.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/coverage-matrix.json#L14-L21)

#### `term.data.synthetic`
- **Label:** `synthetic fixture flag` (alt: `synthetic`)
- **Upper class:** `upper.Status`
- **Definition:** Boolean flag (`synthetic: true`) marking a non-real fixture record. Synthetic records belong strictly in `examples/` or `tests/` and are rejected in `catalog/proposals/`.
- **Datatype:** `boolean`
- **Cite:** [`examples/synthetic-dataset-record.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/examples/synthetic-dataset-record.json#L6), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L59-L61), [`AGENTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/AGENTS.md#L26)

#### `term.status.unknown`
- **Label:** `unknown value` (alt: `not assessed`, `not counted`)
- **Upper class:** `upper.Status`
- **Definition:** Explicit representation of missing or unverified evidence (`"unknown"`, `"Not Assessed"`, `"Not Collected"`, or `null`). Never coerced to `0`, `false`, `allowed`, or complete coverage.
- **Cite:** [`docs/RESEARCH_METHOD.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/RESEARCH_METHOD.md#L21-L28), [`AGENTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/AGENTS.md#L24)

### Review, Roles & Planning (`WorkItem` kept separate from domain data)

#### `term.review.kind`
- **Label:** `review kind`
- **Upper class:** `upper.Classification`
- **Definition:** Closed three-value review domain (`rights`, `editorial`, `evidence`) required independently on a record before it can enter `eligible` or `published`.
- **Datatype:** `enum`
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L436-L443), [`docs/PUBLICATION_POLICY.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/PUBLICATION_POLICY.md#L12)

#### `term.review.outcome`
- **Label:** `review decision`
- **Upper class:** `upper.Status`
- **Definition:** Closed two-value outcome (`accepted`, `changes_requested`) on a record review, paired with `reviewer` (must differ from `proposed_by`) and `reviewed_on` date.
- **Datatype:** `enum`
- **Cite:** [`schemas/dataset-record.schema.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/schemas/dataset-record.schema.json#L448-L459), [`scripts/validate_catalog.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/validate_catalog.py#L126-L130)

#### `term.role.decision_role`
- **Label:** `decision role` (alt: `proposer`, `independent reviewer`, `approver`)
- **Upper class:** `upper.Role`
- **Definition:** Functional governance role (`Proposer`, `Independent reviewer`, `Approver`) separate from GitHub access roles (`Contributor`, `Early contributor`, `Maintainer`, `Organization admin`). An `Approver` must be a person (never an automation account) and neither the proposer nor the PR author.
- **Cite:** [`docs/GOVERNANCE.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/GOVERNANCE.md#L14-L42), [`docs/GOVERNANCE.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/GOVERNANCE.md#L77-L105)

#### `term.work.work_package`
- **Label:** `work package` (alt: `DATA-NN.NN`)
- **Upper class:** `upper.WorkItem`
- **Definition:** Repo-internal planning unit (`DATA-NN.NN`) under a `DATA-NN` epic in `planning/project-backlog.json`, carrying checklist tasks (`Tn`) and subtasks (`Sm`). Stable `DATA-*` IDs are independent of GitHub issue numbers (`planning/issue-map.json`) and belong to the planning module, not dataset records.
- **Datatype / Pattern:** `identifier` (`DATA-\d{2}\.\d{2}`)
- **Cite:** [`docs/DELIVERY_PLAN.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/DELIVERY_PLAN.md#L9-L82), [`scripts/planlib.py`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/scripts/planlib.py#L18-L24), [`AGENTS.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/AGENTS.md#L18)

#### `term.work.decision_register_entry`
- **Label:** `decision register entry` (alt: `DEC-NNN`)
- **Upper class:** `upper.WorkItem`
- **Definition:** Governance decision record in `planning/decision-register.json` with status `proposed`, `accepted`, `superseded`, or `rejected`, `evidence` pointers, and `acceptance_requirement`. Kept in the planning/governance module outside product/dataset checks.
- **Datatype / Pattern:** `identifier` (`DEC-\d{3}`)
- **Cite:** [`docs/GOVERNANCE.md`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/docs/GOVERNANCE.md#L107-L128), [`planning/decision-register.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/planning/decision-register.json#L1-L115)

---

## 3. Ambiguous or Clashing Labels (Disambiguation Table)

| Label | Distinct Meanings in This Repo / Org | Disambiguated Term IDs |
| --- | --- | --- |
| **Benchmark** | (1) Entity `kind: "benchmark"` (an evaluation instrument with scoring protocol); (2) `Evaluation Benchmark` option in `category`; (3) dataset-as-instrument (e.g., GSM8K stored as `dataset.gsm8k` with external runs) | `term.benchmark.suite`, `term.dataset.category`, `term.benchmark.run` |
| **Version** | (1) Publisher label or immutable host revision (`dataset.<slug>@<label>`); (2) `schema_version` (`0.1.0` / `1.0.0`); (3) governance/charter doc version | `term.dataset.version` (schema/doc versions are separate metadata) |
| **Source** | (1) Cited evidence artifact (`source.<slug>`); (2) discovery source class (`Academic and preprint`, etc.); (3) upstream provider/origin in other org repos | `term.evidence.source` |
| **Publisher** | (1) Dataset/benchmark issuer (`publisher.name`, `publisher.source_id`); (2) source document publisher (`sources[].publisher`); (3) `external_ids[].issuer` | `publisher` role vs `external_ids[].issuer` (`term.identifier.external_id`) |
| **Split** | (1) Named partition inside exactly one version (`split_id`); (2) standalone derived release with its own `dataset.<slug>` and `subset_of` edge | `term.dataset.split` vs `term.dataset.dataset` + `term.dataset.relationship` |
| **Status / State** | Five separate state machines: `publication_state`, `rights_status`, Project `Status`, decision `status`, and `Acceptance Status` | `term.publication.state`, `term.rights.status`, `term.review.outcome`, `term.work.decision_register_entry` |
| **Review / Reviewed** | (1) Record review `kind` (`rights`, `editorial`, `evidence`); (2) boolean `permissions[].reviewed`; (3) PR independent review (analysis vs human approval) | `term.review.kind`, `term.rights.decision`, `term.role.decision_role` |
| **License vs Rights vs Consent** | Publicly accessible != permitted; license text != per-use permission decision != participant consent/opt-out | `term.license.terms`, `term.rights.status`, `term.rights.decision`, `term.rights.consent` |
| **Restricted** | (1) `access_classification: "Restricted/Sensitive"`; (2) `rights_status: "Restricted"` | `term.rights.access_classification`, `term.rights.status` |
| **Withdrawn vs Withheld** | `withheld` = rejected before release (never released); `withdrawn` = dated takedown with tombstone and non-reused ID | `term.publication.state`, `term.integrity.withdrawal` |
| **Not Assessed / Not Applicable / Unknown / `null`** | `Not Assessed` = pending evaluation; `Not Applicable` = process item; `unknown` / `null` = unstated or uncounted (never `0` or `false`) | `term.status.unknown` |
| **Size** | `splits[].size` (`{value|null, unit}`) is item/row count, not byte size and not `term.model.parameters` (`parameter count`) | `term.dataset.split_size` |
| **Format** | `versions[].formats` (e.g., `["jsonl"]`) are dataset distribution file formats, distinct from `term.model.format` (model weight serialization) | `versions[].formats` (kept separate from `term.model.format`) |

---

## 4. Enumerations & Units Summary

- **Dates:** ISO 8601 `YYYY-MM-DD` (`released_on`, `accessed_on`, `announced_on`, `reviewed_on`, `proposed_on`, `accepted_on`). Future dates are rejected by `validate_catalog.py`.
- **Split size units:** Free-text `string` in schema `0.1.0` (e.g., `"examples"` in [`examples/synthetic-dataset-record.json`](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/examples/synthetic-dataset-record.json#L20)). Unknown size is `null`, never `0`.
- **ID patterns (`schemas/dataset-record.schema.json`):**
  - `record_id`: `(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*`
  - `version_id`: `(dataset|benchmark)\.[a-z0-9][a-z0-9._-]*@[A-Za-z0-9._+-]+`
  - `split_id`: `[a-z0-9][a-z0-9._-]*`
  - `source_id`: `source\.[a-z0-9][a-z0-9._-]*`
- **Closed enums in `schemas/dataset-record.schema.json`:**
  - `kind`: `dataset`, `benchmark`
  - `external_ids[].kind`: `doi`, `host_id`, `arxiv`, `url`, `other`
  - `rights.permissions[].use`: `training`, `evaluation`, `commercial`, `redistribution`, `derivatives`, `metadata_display`
  - `rights.permissions[].decision`: `allowed`, `conditional`, `prohibited`, `unknown`
  - `relationships[].predicate`: `derived_from`, `subset_of`, `superseded_by`, `translated_from`, `mirrors`, `evaluates_with`
  - `sources[].role`: `publisher_page`, `dataset_card`, `paper`, `license_text`, `terms_of_use`, `notice`, `host_page`
  - `publication_state`: `candidate`, `withheld`, `eligible`, `published`, `withdrawn`
  - `reviews[].kind`: `rights`, `editorial`, `evidence`
  - `reviews[].decision`: `accepted`, `changes_requested`
- **Controlled Project lists (`planning/project-backlog.json` & `docs/TAXONOMY.md`):** `Dataset Modality`, `Dataset Category`, `Access Classification`, `License/Rights Status`, `Evidence Confidence`, `Source Freshness`, `Dependency Status`, `Release Phase`, `Acceptance Status`.

---

Copy of [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-datasets/blob/main/GLOSSARY.md) in `pick-your-ai-datasets`, version `0bdc680`. The original is the official version.
