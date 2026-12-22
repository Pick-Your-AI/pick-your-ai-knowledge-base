# Market glossary

Download: [PDF](Pick-Your-AI-Market-Glossary.pdf) · [Word](Pick-Your-AI-Market-Glossary.docx) · [web page](Pick-Your-AI-Market-Glossary.html) (download and open in a browser)

*From pick-your-ai-market. Original title: Market & Competitive Intelligence Glossary (draft)*

Draft vocabulary mapping for [`#12`](https://github.com/Pick-Your-AI/pick-your-ai-market/issues/12) and [`#14`](https://github.com/Pick-Your-AI/pick-your-ai-market/issues/14), anchored in [INDEX.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/INDEX.md).

- **Pinned Knowledge-Base reference:** [`dictionary/upper.json`](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/upper.json) and [`dictionary/terms.json`](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363c509d91bd800086ca124be5f181ae9a02/dictionary/terms.json) at commit `2927363c509d91bd800086ca124be5f181ae9a02`.
- **Status discipline:** Every `term.market.*`, `term.evidence.*`, `term.status.*`, and `term.time.*` proposal below is **`draft`** pending maintainer review and `Knowledge-Base` consolidation. Reused `term.meta.*` and Research-owned `term.*` entries show their current status in `dictionary/terms.json`; reusing a frozen meta definition does not freeze this repository's draft domain vocabulary.

## 1. Shared vocabulary foundation concepts (reused from `Knowledge-Base`)

Definitions below match `dictionary/terms.json` at `2927363c509d91bd800086ca124be5f181ae9a02`.

| ID | Label | Upper class | KB status | Local use |
| --- | --- | --- | --- | --- |
| `term.meta.index` | index | `upper.Document` | `frozen` | [INDEX.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/INDEX.md) source map of where market terms and rules live. |
| `term.meta.glossary` | glossary | `upper.Document` | `frozen` | This draft mapping from labels to concept IDs and operational definitions. |
| `term.meta.dictionary` | dictionary | `upper.Document` | `frozen` | External `Knowledge-Base/dictionary/` source of truth; not duplicated here. |
| `term.meta.codeowners` | CODEOWNERS | `upper.Rule` | `frozen` | Scoped review mapping in [.github/CODEOWNERS](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/.github/CODEOWNERS); enforcement depends on separate repo settings. |
| `term.meta.llms_txt` | llms.txt | `upper.Document` | `frozen` | Static repository entry point in [llms.txt](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/llms.txt); not a hosted web endpoint. |
| `term.meta.roadmap` | roadmap | `upper.Document` | `draft` | Local milestones in [ROADMAP.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/ROADMAP.md) rolled up to `Knowledge-Base#10`. |
| `term.meta.agents_md` | AGENTS.md | `upper.Document` | `draft` | [AGENTS.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/AGENTS.md) contributor and agent instructions; org-wide SSOT rollout remains incomplete. |

## 2. Proposed market research & evidence concepts (`draft`)

| Proposed ID | Label | Upper class | Operational definition | Source citation |
| --- | --- | --- | --- | --- |
| `term.evidence.source` | primary source | `upper.Evidence` | Cited origin for a market claim or observation, carrying source URL, publisher, public locator, and required access date. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L62), [CONTRIBUTING.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/CONTRIBUTING.md#L14) |
| `term.evidence.claim` | supported claim | `upper.Claim` | A scoped assertion linked to a source or vendor statement, annotated with claim scope, confidence, and limitations rather than treated as measured fact. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L62), [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md#L22) |
| `term.evidence.class` | evidence class | `upper.Evidence` | Graded provenance category separating `observed`, `documented`, `vendor claim`, `published claim`, `independent measurement`, `estimate`, `program description`, `participant report` (reserved for `#63`), and `unknown`. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L62), [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md#L22), [discovery-route.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/discovery-route.md#L20) |
| `term.evidence.confidence` | evidence confidence | `upper.Status` | Epistemic confidence assessment recorded alongside limitations; distinct from `term.evidence.class`. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L62) |
| `term.status.unknown` | unknown | `upper.Status` | Explicit state indicating insufficient evidence (`unknown`, `not stated`, `not observable`); never coerced to zero, free (`$0`), false, or capability support. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L62), [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md#L17-L22) |
| `term.time.checked_at` | access date | `upper.Scope` | ISO calendar date (and local timestamp where applicable) when a public source or schedule was checked. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L62), [discovery-route.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/discovery-route.md#L5) |
| `term.market.research_area` | research area | `upper.Classification` | Closed 4-area scope partitioning market work (`Competitors & Positioning`, `Customers & Demand`, `Pricing & Business Models`, `Product Strategy & Validation`). | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L41-L48) |
| `term.market.evidence_manifest` | evidence manifest | `upper.Document` | Versioned list of external source links and pinned revisions kept in Git instead of raw datasets, model weights, or large evidence downloads. | [CONTRIBUTING.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/CONTRIBUTING.md#L16) |
| `term.market.observation_row` | observation row | `upper.Evidence` | Structured nine-field record (`candidate \| task \| surface/version \| date \| exact action \| outcome \| evidence class \| public locator \| limits`), one row per product x task x surface. | [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md#L22) |
| `term.market.stop_record` | stop record | `upper.Evidence` | Structured seven-field CES discovery-route record (`public URL \| date/time checked \| question \| observation or documented claim \| unit / version \| exclusion \| next owner`). | [discovery-route.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/discovery-route.md#L24) |
| `term.market.public_observation_protocol` | public-observation protocol | `upper.Activity` | Observation-only evaluation procedure over public product surfaces without interviews, participant recruitment, account creation, uploads, or paid jobs. | [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md#L3-L20) |
| `term.market.fieldwork_gate` | fieldwork gate | `upper.Rule` | Pre-contact approval requirement routed to `pick-your-ai-research#63` covering recruitment channel, consent text, access owner, storage, retention/deletion, and aggregate-release controls. | [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md#L34) |
| `term.market.hypothesis` | market hypothesis | `upper.Claim` | Unconfirmed proposition (`H1`–`H3`) paired with neutral prompts and explicit falsification conditions awaiting authorized research. | [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md#L28-L32) |
| `term.market.quoted_figure` | quoted figure | `upper.Measurement` | Market-observed number or percentage carrying explicit unit, period, currency, region, baseline, and exclusions; never promoted to a catalog price without an explicit baseline and Research ownership. | [CONTRIBUTING.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/CONTRIBUTING.md#L14), [discovery-route.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/discovery-route.md#L9-L10) |
| `term.market.handoff` | research handoff | `upper.Activity` | Transferring scoped market findings, counts, and limitations to a receiving Research or Sustainability issue; complete only when the receiving owner accepts. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L64) |
| `term.market.assignee` | accepted assignee | `upper.Role` | Individual issue owner who has accepted operational responsibility; distinct from GitHub team membership or repository permissions. | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L39) |
| `term.market.research_team` | market team | `upper.Agent` | Repository team (`@Pick-Your-AI/market-competitive-intelligence`) and lead-maintainer team (`@Pick-Your-AI/lead-maintainers-market-competitive-intelligence`). | [README.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/README.md#L39) |
| `term.market.accepted_ownership` | accepted operational ownership | `upper.Status` | Operational ownership explicitly accepted by a role holder, tracked separately from team membership or write permissions. | [CONTRIBUTING.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/CONTRIBUTING.md#L40-L43) |
| `term.market.escalation_ladder` | escalation ladder | `upper.Rule` | Ordered decision-routing sequence (`repository team -> maintainer -> lead maintainer -> parent teams -> CompleteDotTech`) with explicit dispositions (`unresolved`, `vacant`, `pending-acceptance`, `inaccessible`). | [CONTRIBUTING.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/CONTRIBUTING.md#L38-L41) |
| `term.market.routing_snapshot` | routing snapshot | `upper.Document` | Private operator-refreshed roster JSON kept outside public Git and bounded by an explicit operator-selected `--max-age-seconds`. | [CONTRIBUTING.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/CONTRIBUTING.md#L45-L59) |

## 3. Upstream technical concepts referenced here (owned by `pick-your-ai-research`)

`pick-your-ai-market` references technical model, runtime, hardware, and pricing terms only as pointers or chooser context; it does not define or override their canonical schemas.

| Existing KB ID | Label | Upper class | KB status | Ownership boundary |
| --- | --- | --- | --- | --- |
| `term.model.release` | model release | `upper.Artifact` | `draft` | Owned by `pick-your-ai-research`; referenced in CES public observation (e.g., `Qwen3-4B`). |
| `term.engine.inference_engine` | inference engine | `upper.Artifact` | `draft` | Owned by `pick-your-ai-research`; referenced when comparing public runtime surfaces. |
| `term.compute.backend` | compute backend | `upper.Classification` | `draft` | Owned by `pick-your-ai-research`; distinct from an ONNX-style execution provider or service provider. |
| `term.compute.accelerator` | accelerator | `upper.Artifact` | `draft` | Owned by `pick-your-ai-research`; hardware target in the model/runtime/device triple. |
| `term.compute.sku` | compute SKU | `upper.Offering` | `draft` | Owned by `pick-your-ai-research`; machine offering in a region. |
| `term.cost.monthly_total` | estimated monthly cost | `upper.Measurement` | `draft` | Owned by `pick-your-ai-research`; distinct from unbaselined market `term.market.quoted_figure` claims. |

## 4. Ambiguous labels requiring disambiguation

| Ambiguous label | Separate meanings in this repo | Preferred mapping / rule |
| --- | --- | --- |
| `model` | (1) AI model release (`Qwen3-4B`); (2) commercial business model (`Pricing & Business Models`). | Use `term.model.release` for AI models; spell out `business model` for commercial monetization. |
| `provider` | (1) Runtime execution provider (e.g., ONNX/Ryzen AI backend); (2) model or API provider. | Specify `execution provider` vs `model publisher` / `API provider`. |
| `evidence` | (1) Primary-source record; (2) `evidence class` enum; (3) external evidence artifact/manifest. | Separate `term.evidence.source`, `term.evidence.class`, and `term.market.evidence_manifest`. |
| `claim` | (1) Unverified vendor assertion (`vendor claim`); (2) `supported claim` tied to cited evidence. | Always attach `term.evidence.class` (`vendor claim` vs `observed`/`documented`/`independent measurement`). |
| `unknown` | (1) Epistemic evidence status; (2) unstated version or missing price (`a missing price is not free`). | Map to `term.status.unknown`; never treat missing price as `$0`. |
| `research` | (1) Generic market research activity; (2) `pick-your-ai-research` repository. | Capitalize or link `pick-your-ai-research` when naming the upstream repository. |
| `contract` | Frozen v1 technical schema in `pick-your-ai-research`, not a legal agreement. | Refer explicitly to `Research frozen v1 contract`. |
| `owner` | (1) Accepted issue assignee; (2) fieldwork data `access owner`; (3) GitHub team/repo maintainer. | Distinguish `term.market.assignee`, fieldwork access owner (`#63`), and `CODEOWNERS` review team. |
| `handoff` | Scoped findings routed to a receiving issue (not an issue transfer or ownership grant). | Map to `term.market.handoff`; incomplete until the receiving owner accepts. |

---

Copy of [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/GLOSSARY.md) in `pick-your-ai-market`, version `82c4c07`. The original is the official version.
