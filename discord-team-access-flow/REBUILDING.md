# Rebuilding the Discord team access flow guide

Contributor instructions for editing and verifying all five files in `discord-team-access-flow/`. These notes live beside `discord-team-access-flow/README.md` instead of inside it so maintenance instructions are not rendered into the member-facing HTML, PDF, and Word downloads.

## The five onboarding files

| File | Role | How it is maintained |
|----|----|----|
| [`discord-team-access-flow/README.md`](README.md) | Editable Markdown source | Edit by hand. Keep `# Pick Your AI` and the long dash after it at the start of the first line, or the build fails. Everything after the `# ` title and `Download:` line renders into the three downloads. |
| [`discord-team-access-flow/team-access-flow.html`](team-access-flow.html) | Illustrated walkthrough | Edit by hand. Untouched by the guide build script. |
| [`discord-team-access-flow/Pick-Your-AI-Discord-Team-Access-Flow.html`](Pick-Your-AI-Discord-Team-Access-Flow.html) | Web download | Generated from `README.md`. Never edit by hand. |
| [`discord-team-access-flow/Pick-Your-AI-Discord-Team-Access-Flow.pdf`](Pick-Your-AI-Discord-Team-Access-Flow.pdf) | PDF download | Generated from `README.md`. Never edit by hand. |
| [`discord-team-access-flow/Pick-Your-AI-Discord-Team-Access-Flow.docx`](Pick-Your-AI-Discord-Team-Access-Flow.docx) | Word download | Generated from `README.md`. Never edit by hand. |

## Where illustrations and theme assets live

- **Brand tokens, fonts, and logos:** Maintained in [`pick-your-ai-brand-kit`](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit) (`tokens/tokens.css`, `fonts/fonts.css`, `fonts/dm-sans-var.woff2`, and `logo/*`). The web and PDF downloads and `team-access-flow.html` use v1.0.1 tokens and `var(--color-*)` styling. The Word download does not: `scripts/build_guides.py` sets its colors and fonts (Arial and Courier New), and the colors of the `README.md` diagrams.
- **Diagrams in `README.md`:** Authored as `mermaid` fenced code blocks inside `discord-team-access-flow/README.md`. During a build, each `mermaid` block is rasterised to a light/dark PNG pair via `@mermaid-js/mermaid-cli@11`.
- **Diagrams in `team-access-flow.html`:** The nine diagrams in `team-access-flow.html` are inline SVGs with no separate tracked Mermaid source files. Update them directly inside `team-access-flow.html`.

## Verified generation path

`main` does not yet include an in-repo guide builder (`scripts/` currently holds `check_dictionary.py` and `report_index_coverage.py`, while `documents/build/build.py` builds `documents/` from `manifest.py` rather than top-level guides).

The guide generator `scripts/build_guides.py` is proposed in [PR #81](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/81) (checked at head `4de7c08`). It covers four guides (`discord-team-access-flow`, `discord-reporting-structure`, `outreach-workflows`, and `ces-2027-workflow`). `discord-raid-response` and `best-practices` are outside its current `GUIDES` map.

### Prerequisites (once PR #81 lands)

- `uv` and Python 3
- `pandoc` 3.8 or later
- Node.js / `npx` (for `@mermaid-js/mermaid-cli@11`)
- Chromium or Google Chrome
- A local checkout of `pick-your-ai-brand-kit` (passed via `--kit`, `PYA_BRAND_KIT`, or a sibling directory)

### Rebuild command

From the repository root, run:

```sh
uv run scripts/build_guides.py discord-team-access-flow
```

Rebuilding updates the three `Pick-Your-AI-Discord-Team-Access-Flow.{html,pdf,docx}` downloads. It also resets the `Download:` line in `README.md` to its standard text, so check that file's diff too. It does not modify `team-access-flow.html`.

### Workaround until PR #81 merges

Until `scripts/build_guides.py` is merged to `main`, there is no in-repo build command:

1. Edit `discord-team-access-flow/README.md` and `discord-team-access-flow/team-access-flow.html` directly.
2. State in your pull request whether the three downloads were rebuilt and which revision of `scripts/build_guides.py` was used, or note that they are queued for the five-file rebuild in [issue #117](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/117).

## Inspection checklist

Coordinate final five-file checks with [issue #117](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/117):

1. **Markdown and walkthrough parity:** Confirm headings, commands, voting rules, and examples match across `README.md` and `team-access-flow.html`.
2. **Web download (`Pick-Your-AI-Discord-Team-Access-Flow.html`) and `team-access-flow.html`:** Open both in a browser, test light and dark themes, check keyboard navigation and focus rings, and verify the walkthrough link target.
3. **PDF (`Pick-Your-AI-Discord-Team-Access-Flow.pdf`):** Check page breaks, tables, and both rendered diagrams.
4. **Word (`Pick-Your-AI-Discord-Team-Access-Flow.docx`):** Check tables, confirm no local filesystem paths appear, verify `word/media` contains the logo and rendered diagrams, and compare extracted text against `README.md` (PDF and DOCX embed build timestamps, so compare extracted text rather than raw bytes).
