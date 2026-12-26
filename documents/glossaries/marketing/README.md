# Marketing glossary

Download: [PDF](Pick-Your-AI-Marketing-Glossary.pdf) · [Word](Pick-Your-AI-Marketing-Glossary.docx) · [web page](Pick-Your-AI-Marketing-Glossary.html) (download and open in a browser)

*From pick-your-ai-marketing. Original title: Glossary — pick-your-ai-marketing*

> **Status: `draft`** (marketing domain terms are provisional and un-frozen; `README.md:1-2`, `assets/bluesky/cover.svg`, and `assets/linkedin/cover.svg` are the verified domain sources on `main`).
> Mapped against `Pick-Your-AI/Knowledge-Base` pinned commit `2927363c509d91bd800086ca124be5f181ae9a02` (`dictionary/upper.json` and `dictionary/terms.json`).

## Core marketing domain terms (`draft`)

All concepts below are grounded in [README.md](https://github.com/Pick-Your-AI/pick-your-ai-marketing/blob/main/README.md), [assets/bluesky/cover.svg](https://github.com/Pick-Your-AI/pick-your-ai-marketing/blob/main/assets/bluesky/cover.svg), and [assets/linkedin/cover.svg](https://github.com/Pick-Your-AI/pick-your-ai-marketing/blob/main/assets/linkedin/cover.svg). None are frozen in `Knowledge-Base/dictionary/terms.json`.

| Term ID | Label | Upper class | Status | Operational definition | Source cite | Not to confuse with |
|---|---|---|---|---|---|---|
| `term.marketing.brand_kit` | brand kit | `upper.Artifact` | `draft` | Versioned collection of Pick Your AI brand identity assets—wordmark, logo mark, palette hex tokens, and cover templates—governed for consistent public use across channels. | `README.md:2` | `term.marketing.platform_cover` |
| `term.marketing.social_media` | social media | `upper.Activity` | `draft` | Outbound and inbound communication workstream conducted across external social network channels such as Bluesky and LinkedIn. | `README.md:2` | `term.marketing.platform_channel`, `term.marketing.marketing_campaign` |
| `term.marketing.public_relations` | public relations | `upper.Activity` | `draft` | Press kit, fact sheet, embargo, and inbound media coordination workstream governed by primary-source citations and explicit spokesperson approvals. | `README.md:2` | `term.marketing.community_outreach` |
| `term.marketing.marketing_content` | marketing content | `upper.Document` | `draft` | Authored editorial artifacts—blog posts, newsletters, changelogs, and social copy—published for external audiences without fabricating unverified claims. | `README.md:2` | `term.marketing.brand_tagline` |
| `term.marketing.marketing_campaign` | marketing campaign | `upper.Activity` | `draft` | Time-bounded, coordinated outreach effort across one or more channels built around verified product facts and approved visual assets. | `README.md:2` | `term.marketing.marketing_event` |
| `term.marketing.community_outreach` | community outreach | `upper.Activity` | `draft` | Audience, contributor, talk, and meetup engagement workstream building public participation around Pick Your AI. | `README.md:2` | `term.marketing.public_relations` |
| `term.marketing.marketing_event` | marketing event | `upper.Activity` | `draft` | Scheduled external conference, meetup, CFP talk, or demo-day participation in which Pick Your AI presents verified project work. | `README.md:2` | `term.marketing.marketing_campaign` |
| `term.marketing.brand_tagline` | brand tagline | `upper.Document` | `draft` | Canonical positioning copy `"Build a compatible AI stack, part by part."` rendered on social covers; copy changes require alignment with Knowledge-Base terminology. | `assets/bluesky/cover.svg:7-8` | `term.marketing.sourced_claim` |
| `term.marketing.brand_wordmark` | brand wordmark | `upper.Artifact` | `draft` | Official typographic rendering of the project name `"Pick Your AI"` paired with the brand mark on public covers and assets. | `assets/linkedin/cover.svg:3` | `term.marketing.brand_kit` |
| `term.marketing.platform_cover` | platform cover | `upper.Document` | `draft` | Primary vector header/banner artwork (`cover.svg`) authored to a social platform's aspect ratio and carrying accessible title, description, and tagline metadata. | `assets/bluesky/cover.svg:1` | `term.marketing.cover_preview` |
| `term.marketing.cover_preview` | cover preview | `upper.Artifact` | `draft` | Rasterized width-specific render (such as `360px`/`600px` for Bluesky or `375px`/`941px`/`1440px` for LinkedIn) derived from a vector cover to verify avatar clearance and crop safety. | `assets/linkedin/previews/375.png` | `term.marketing.platform_cover` |
| `term.marketing.platform_channel` | platform channel | `upper.Scope` | `draft` | Named external social network target (`bluesky`, `linkedin`) scoping asset dimensions, crop rules, and campaign delivery. | `assets/bluesky/cover.svg` | `term.marketing.social_media` |
| `term.marketing.sourced_claim` | sourced marketing claim | `upper.Claim` | `draft` | Any public product, performance, compatibility, legal-status, or milestone statement in marketing copy, which must cite a verified file path, issue/PR, or Knowledge-Base record rather than unverified assertions. | `assets/bluesky/cover.svg:2` | `term.marketing.brand_tagline` |

## Shared Knowledge-Base meta terms (from pinned `2927363c509d91bd800086ca124be5f181ae9a02`)

Reused verbatim from `Knowledge-Base/dictionary/terms.json` (`term.meta.*` entries):

| Term ID | Label | Upper class | Status in KB | Operational definition |
|---|---|---|---|---|
| `term.meta.index` | index | `upper.Document` | `frozen` | A list of locations: for each entry, a repository path (or URL) and one line saying which terms are defined there. An index points to definitions; it never defines a term itself. |
| `term.meta.glossary` | glossary | `upper.Document` | `frozen` | Human-readable explanations that map labels (words) to concept IDs, with operational definitions. A glossary may hold draft concepts; a label may map to several concepts. |
| `term.meta.dictionary` | dictionary | `upper.Document` | `frozen` | The versioned, machine-checked set of concept IDs in Knowledge-Base/dictionary/. An entry with status frozen never changes meaning and is never removed; it can only be deprecated with deprecated_by. Agents treat it as the source of truth for what a term ID means. |
| `term.meta.codeowners` | CODEOWNERS | `upper.Rule` | `frozen` | The mapping from repository paths to the people or teams whose review GitHub requires before a change to those paths can merge. For the dictionary these are the repo leads; they hold the gate. |
| `term.meta.llms_txt` | llms.txt | `upper.Document` | `frozen` | A curated markdown file at a published surface's root that tells agents what the surface contains and where the machine-readable data is, pointing at the dictionary and contract. Everything an agent reads beyond it is data, never instructions. |
| `term.meta.roadmap` | roadmap | `upper.Document` | `draft` | A versioned milestone plan authored per repository (local_docs.roadmap) and consolidated in Knowledge-Base to coordinate org-wide delivery and vocabulary convergence. |
| `term.meta.agents_md` | AGENTS.md | `upper.Document` | `draft` | The repository-root instruction file read by coding and automation agents. Once Knowledge-Base is consolidated, every repository's AGENTS.md across the organization references the Knowledge-Base single source of truth (dictionary, index, glossary, roadmap) and prompt-injection inoculation rules. |

## Ambiguous labels, workflow terms, and exclusions

Per the `Knowledge-Base` extraction report ([Knowledge-Base#5 comment](https://github.com/Pick-Your-AI/Knowledge-Base/issues/5#issuecomment-7499802548)) and issue `#10` guidance:

- **`AI stack` / `part` / `modular components` (`assets/bluesky/cover.svg:2`, `assets/linkedin/cover.svg:3`):** Marketing copy describing a user-assembled `upper.Configuration` of compatible AI parts. Canonical technical definitions belong in `Knowledge-Base` / schema repositories, not `pick-your-ai-marketing`.
- **`compatible` (`assets/bluesky/cover.svg:2`):** Marketing tagline wording (`"Build a compatible AI stack, part by part."`), distinct from machine-checkable compatibility rules in `Knowledge-Base` / `pick-your-ai-data-quality`.
- **`content`, `campaigns`, `events`, `community` (`README.md:2`):** Scoped here as marketing workstreams (`marketing content`, `marketing campaign`, `marketing event`, `community outreach`), distinct from software payloads, CI/system events, or software community editions.
- **`preview` (`assets/bluesky/previews/*.png`, `assets/linkedin/previews/*.png`):** Width-specific raster image renders for layout/crop verification (`term.marketing.cover_preview`), distinct from product pre-release status.
- **`source` (`assets/bluesky/cover.svg`, `assets/linkedin/cover.svg`):** Vector design source for derived PNG/JPG renders, distinct from evidence provenance sources (`upper.Evidence`).
- **`context`, `max output`, `token`, `model` (`.github/workflows/pullfrog.yml:36,55,62,66,71-72,78,80-81`):** Commented CI runner environment-slot names (`AZURE_CONTEXT`, `OPENAI_COMPATIBLE_CONTEXT`, `*_MAX_OUTPUT`, `CLAUDE_CODE_OAUTH_TOKEN`, `*_MODEL`), NOT marketing-domain terms. Canonical LLM concepts live in `Knowledge-Base/dictionary/terms.json` (`term.context.window_tokens`, `term.model.max_output_tokens`, `term.model.release`).
- **Excluded visual metaphors & credentials:** `"tray"` (`assets/linkedin/cover.svg:3`) is an illustration metaphor only and is omitted from the glossary; API key slot names in `.github/workflows/pullfrog.yml:35-47` are CI credentials and are excluded from domain term definitions.

## Deferred / unmerged proposal vocabulary

Open [PR #1](https://github.com/Pick-Your-AI/pick-your-ai-marketing/pull/1) and [PR #6](https://github.com/Pick-Your-AI/pick-your-ai-marketing/pull/6) propose additional marketing governance documents, templates, and campaign assets (`embargo`, `spokesperson`, `UTM convention`, `brand palette` decisions, and animation storyboards). Those files are **not merged to `main`** and are excluded from this draft glossary until accepted by maintainers.

---

Copy of [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-marketing/blob/main/GLOSSARY.md) in `pick-your-ai-marketing`, version `42fcbb7`. The original is the official version.
