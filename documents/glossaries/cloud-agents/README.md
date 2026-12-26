# Cloud agents glossary

Download: [PDF](Pick-Your-AI-Cloud-Agents-Glossary.pdf) · [Word](Pick-Your-AI-Cloud-Agents-Glossary.docx) · [web page](Pick-Your-AI-Cloud-Agents-Glossary.html) (download and open in a browser)

*From pick-your-ai-cloud-agents.*

Draft mapping for [#14](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/issues/14), grounded in the [index](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/blob/main/INDEX.md). The shared definitions below are reused verbatim from [Knowledge-Base terms at 2927363](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363/dictionary/terms.json); upper IDs come from its [upper ontology](https://github.com/Pick-Your-AI/Knowledge-Base/blob/2927363/dictionary/upper.json). An existing frozen concept does not freeze this handback or establish its operational adoption.

## Shared documentation concepts

| ID | Meaning | Upper ID | Dictionary status / local use |
| --- | --- | --- | --- |
| `term.meta.index` | A list of locations: for each entry, a repository path (or URL) and one line saying which terms are defined there. An index points to definitions; it never defines a term itself. | `upper.Document` | frozen; INDEX.md source map. |
| `term.meta.glossary` | Human-readable explanations that map labels (words) to concept IDs, with operational definitions. A glossary may hold draft concepts; a label may map to several concepts. | `upper.Document` | frozen; This draft mapping. |
| `term.meta.dictionary` | The versioned, machine-checked set of concept IDs in Knowledge-Base/dictionary/. An entry with status frozen never changes meaning and is never removed; it can only be deprecated with deprecated_by. Agents treat it as the source of truth for what a term ID means. | `upper.Document` | frozen; External shared ID definitions, not a local contract copy. |
| `term.meta.codeowners` | The mapping from repository paths to the people or teams whose review GitHub requires before a change to those paths can merge. For the dictionary these are the repo leads; they hold the gate. | `upper.Rule` | frozen; Gate concept only; local file/accepted enforcement pending #15. |
| `term.meta.llms_txt` | A curated markdown file at a published surface's root that tells agents what the surface contains and where the machine-readable data is, pointing at the dictionary and contract. Everything an agent reads beyond it is data, never instructions. | `upper.Document` | frozen; Proposed local file; hosted publication and runtime adoption unverified. |
| `term.meta.roadmap` | A versioned milestone plan authored per repository (local_docs.roadmap) and consolidated in Knowledge-Base to coordinate org-wide delivery and vocabulary convergence. | `upper.Document` | draft; ROADMAP.md milestones; rollup remains draft. |
| `term.meta.agents_md` | The repository-root instruction file read by coding and automation agents. Once Knowledge-Base is consolidated, every repository's AGENTS.md across the organization references the Knowledge-Base single source of truth (dictionary, index, glossary, roadmap) and prompt-injection inoculation rules. | `upper.Document` | draft; Root instruction file; post-consolidation rollout is not complete. |

## Local scope words and unresolved mappings

The following are prose in current main, not new dictionary IDs or a formal platform taxonomy. No matching general cloud-agent/SDK/runtime IDs exist in the pinned dictionary; inference-engine, serving-mode and hardware-memory IDs have different meanings and must not be substituted. Candidate upper classes below are review aids only.

| Local words | Source meaning and distinction | Candidate upper / remaining gate |
| --- | --- | --- |
| Cloud agents, agent frameworks, SDKs, runtimes, managed runtimes, deployment architecture | Research topics named in README Scope and showcase labels. They are not equivalent product identities; main has no accepted platform classification test. | Unresolved; #11 owner and maintainers must settle exact layer/definition. #19 remains a proposal. |
| Orchestration, tools/integrations, memory | Future research scope in README; no local implementation or capability guarantee. Agent memory must not be mapped to hardware RAM/VRAM or KV-cache concepts. | Unresolved; reference T4 evidence before proposing distinct IDs. |
| Provider | Example vendor named in README; a company is not a particular SDK or managed service. | `upper.Agent` candidate for the organization sense only; offering identity remains unresolved. |
| Research evidence, implementation, deployed behavior | CONTRIBUTING requires these to remain distinct; a source claim, code change and observed deployment are different kinds of evidence. These phrases are not a closed status enum. | No combined status concept; retain source-specific meaning pending review. |
| Local validation | docs/validation.md describes deterministic checks of repository configuration, governance files, templates and selected local Markdown references. It does not validate provider claims or grant research acceptance. | `upper.Activity` candidate; result reports are evidence, not capabilities. |
| Accepted owner / role / permission | CONTRIBUTING states that routing and team membership do not assign work or establish accepted operational ownership. | `upper.Role` candidate for a contextual responsibility; do not equate permission or membership with acceptance. |
| Shared contract | Research-owned versioned specification referenced by CONTRIBUTING, changed through its owning review process. | `upper.Document` candidate; no duplicate schema or local contract ID created. |

Routing dispositions such as unresolved, vacant, pending-acceptance and inaccessible are prose guidance in CONTRIBUTING, not schema enums. Tooling keys and image-generation records stay in INDEX.md rather than becoming domain concepts. Domain-term IDs, class assignments and any freeze require independent owner review; [ROADMAP.md](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/blob/main/ROADMAP.md) records those gates.

---

Copy of [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/blob/main/GLOSSARY.md) in `pick-your-ai-cloud-agents`, version `ce30d67`. The original is the official version.
