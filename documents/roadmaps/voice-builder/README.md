# Voice builder roadmap

Download: [PDF](Pick-Your-AI-Voice-Builder-Roadmap.pdf) · [Word](Pick-Your-AI-Voice-Builder-Roadmap.docx) · [web page](Pick-Your-AI-Voice-Builder-Roadmap.html) (download and open in a browser)

*From pick-your-ai-voice-builder. Original title: Roadmap — pick-your-ai-voice-builder*

Local delivery milestones for `Pick-Your-AI/pick-your-ai-voice-builder`, aligned with open issues (`#2`, `#5`, `#8`, `#9`–`#13`) and rolled up to `Pick-Your-AI/Knowledge-Base#10`.

| Milestone                                                  | Scope & Grounding                                                                                                                                                                                                                                                                                                                               | Status        | Target         |
| ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------- | -------------- |
| **M1 — Vocabulary Foundation & KB Handback**               | Publish [INDEX.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/INDEX.md), [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/GLOSSARY.md), [ROADMAP.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/ROADMAP.md), [llms.txt](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/llms.txt), updated [AGENTS.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/AGENTS.md) (`data-quality#9` inoculation), and [.github/CODEOWNERS](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/.github/CODEOWNERS) (`#9`, `#10`, `#11`, `#12`, `#13`); open `vocab/pick-your-ai-voice-builder.yaml` (`handback: draft`) in `Knowledge-Base`. | `in_progress` | KB v0.1        |
| **M2 — Prototype UX Redesign & Performance Pass**          | Land open PR [`#8`](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/pull/8) (`contrib/lmvdz/after-import`) updating `app/` UI rail, comparison views, pagination, performance harness (`scripts/perf.mjs`), and `dist/` bundle build.                                                                                                | `in_progress` | Prototype v0.2 |
| **M3 — Catalog Alignment to Shared v1 Contract**           | Update and land open draft PR [`#2`](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/pull/2) (`contrib/completedottech/voice-import-44`, `internal-discussion#44`) so `catalog_import/source.json` pins `app/catalog.json` and `app/electricity.json` in this repository.                                                            | `in_progress` | Contract v1.0  |
| **M4 — Hosted `voicedemo.pickyour.ai` Worker & Access**    | Unblock Cloudflare account-level `Workers Scripts Edit` and `Zero Trust / Access` permissions ([`#5`](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/issues/5)) to deploy `worker/` (`pickyour-voicedemo-api`) with Email OTP Access, RS256 JWKS verification, and production API keys.                                             | `planned`     | Hosted Demo    |
| **M5 — Contract Extensions & Frozen Dictionary Promotion** | Propose `P1`–`P10` local-capacity/artifact extensions ([docs/CONTRACT_PROPOSAL_DRAFT.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/docs/CONTRACT_PROPOSAL_DRAFT.md)) upstream (`pick-your-ai-research#40`/`#61`), expand adversarial injection fixtures (`data-quality#9`), and promote lead-approved terms to `freeze_request` / `handback: ready` (`#12`).                              | `planned`     | KB v1.0        |

## Issue Cross-Reference

- `#9` — `[vocab] Index: where this repo's vocabulary lives` → [INDEX.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/INDEX.md) (`M1`)
- `#10` — `[vocab] Glossary: confirm this repo's terms and attach them to the upper ontology` → [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/GLOSSARY.md) (`M1`)
- `#11` — `[vocab] CODEOWNERS: name the lead(s) who hold this repo's gate` → [.github/CODEOWNERS](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/.github/CODEOWNERS) (`M1`)
- `#12` — `[vocab] Dictionary: pick terms to freeze and check the ball back` → initiated in `M1` via `Knowledge-Base/vocab/pick-your-ai-voice-builder.yaml` (`handback: draft`, `freeze_request: []`), completed in `M5` once leads select terms to freeze and promote `handback: ready`
- `#13` — `[vocab] llms.txt + prompt-injection inoculation (data-quality#9)` → [llms.txt](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/llms.txt), [AGENTS.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/AGENTS.md) (`M1`, `M5`)
- `#8` — UX redesign and performance pass (`M2`)
- `#2` — Catalog import into traceable v1 projections (`M3`)
- `#5` — Cloudflare account permissions for `voicedemo.pickyour.ai` Worker & Access (`M4`)

---

Copy of [ROADMAP.md](https://github.com/Pick-Your-AI/pick-your-ai-voice-builder/blob/main/ROADMAP.md) in `pick-your-ai-voice-builder`, version `72ad961`. The original is the official version.
