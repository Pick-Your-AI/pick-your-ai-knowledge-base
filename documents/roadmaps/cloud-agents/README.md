# Cloud agents vocabulary roadmap

Download: [PDF](Pick-Your-AI-Cloud-Agents-Vocabulary-Roadmap.pdf) · [Word](Pick-Your-AI-Cloud-Agents-Vocabulary-Roadmap.docx) · [web page](Pick-Your-AI-Cloud-Agents-Vocabulary-Roadmap.html) (download and open in a browser)

*From pick-your-ai-cloud-agents.*

Review draft for [#13–17](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/issues/13), as of 2026-12-08. Status describes this documentation work only; it does not assign an owner, accept research or authorize provider calls.

| Milestone | Status | Completion evidence still needed |
| --- | --- | --- |
| Publish local index, glossary and roadmap | in_progress | Review and merge these documents and reconcile the draft Knowledge-Base handback (#13, #14, #16). |
| Resolve domain definitions and comparison scope | planned | Existing #11 owner and maintainers accept exact offering/layer boundaries; review #12 and the separate #19 proposal. T4/#509 coordination stays with research owners. |
| Confirm vocabulary review gate | planned | Confirm accepted owner, team visibility/write access in both repos and effective required-review settings (#15); then propose local CODEOWNERS if warranted. |
| Converge vocabulary and select freezes | planned | Independent glossary review, resolved IDs, accepted owner/gate and receiving Knowledge-Base review before handback ready. No new freeze requested (#16). |
| Verify agent entry-point adoption | planned | Review local llms.txt/AGENTS.md, verify which agent actually consumes the rule, and exercise synthetic external-text fixtures before claiming workflow-wide adoption (#17). |

Knowledge-Base currently has a machine-checked dictionary with some frozen meta concepts; its upper ontology and other terms still include drafts. Reuse exact meanings and per-entry status, not an assumption that the whole dictionary is frozen. Consolidation and org-wide rollout remain tracked in [Knowledge-Base #10](https://github.com/Pick-Your-AI/Knowledge-Base/issues/10). The proposed `vocab/pick-your-ai-cloud-agents.yaml` remains `handback: draft` with `freeze_request: []`.

No local CODEOWNERS file exists at the source baseline. The README and issue #15 name a proposed lead team, and Knowledge-Base already has a matching path rule; those facts alone do not establish accepted operational ownership or enforceable code-owner review. Preserve existing assignments and the [routing process](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/blob/main/CONTRIBUTING.md#routing-decisions). No recipient selection or access change is made by this roadmap.

The local [AGENTS.md](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/blob/main/AGENTS.md) rule adapts [data-quality #9](https://github.com/Pick-Your-AI/pick-your-ai-data-quality/issues/9) to repository research text. The manual [Pullfrog workflow](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/blob/main/.github/workflows/pullfrog.yml) accepts prompt text; no assertion is made that its remote runtime reads AGENTS.md. Candidate fixture surfaces are synthetic issue/PR bodies and comments, vendor-document excerpts and copied research notes. They are future test inputs, not fixtures or runtime tests delivered here. This repo has no catalog records or deployed llms endpoint to claim as tested.

---

Copy of [ROADMAP.md](https://github.com/Pick-Your-AI/pick-your-ai-cloud-agents/blob/main/ROADMAP.md) in `pick-your-ai-cloud-agents`, version `ce30d67`. The original is the official version.
