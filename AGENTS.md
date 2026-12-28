# AGENTS.md — `Pick-Your-AI/Knowledge-Base`

Shared reference notes, the concept dictionary and vocabulary hand-backs for the Pick Your AI project. Read [README.md](README.md) and [dictionary/README.md](dictionary/README.md) before changing files.

## Decisions and escalation

Ask in the issue or PR first. If a decision is stuck or nobody responds, follow the [escalation guide](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/ESCALATION.md) and this repository's entry, ID `1439241566`, in the [routing policy](https://github.com/Pick-Your-AI/.github/blob/main/governance/escalation-policy.json). The route is [Organization Maintainers](https://github.com/orgs/Pick-Your-AI/teams/organization-maintainers) → its GitHub team maintainers → a lead stage that is still proposed ([Review Leads](https://github.com/orgs/Pick-Your-AI/teams/review-leads), pending acceptance), then CompleteDotTech. Resolve current people with a fresh read, because team membership and access are not accepted ownership. Record any vacant stage and use its [approved interim fallback](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/DECISIONS.md#interim-fallbacks). The dictionary review gate in `.github/CODEOWNERS` is unchanged. To join a team, start in the Pick Your AI Discord: request the GitHub organization through the bot, then use the bot's team picker, where the team's leads and maintainers vote. Nobody is invited to a team directly.

## Guides

Contributor instructions for editing, rebuilding, and inspecting the five Discord onboarding files live in [discord-team-access-flow/REBUILDING.md](discord-team-access-flow/REBUILDING.md). Edit `README.md` and `team-access-flow.html` directly, never hand-edit generated `.html`, `.pdf`, or `.docx` downloads, and rebuild and inspect all affected outputs after the last `README.md` edit once `scripts/build_guides.py` is available.

## Brand and styling

Pick Your AI's look is defined once, in the [brand kit](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit). Follow it instead of inventing styles:

- **Colours:** use the kit's design tokens (`--color-*` from a vendored `tokens/tokens.css` that keeps its version header). Never add a colour that is not in the [palette](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/blob/main/colours.md); for a tint, `color-mix()` a token.
- **Type:** Space Grotesk, DM Sans and IBM Plex Mono through `--font-display`, `--font-body` and `--font-mono`, self-hosted. No Google Fonts or other font CDNs.
- **Logo and name:** copy logo files from the kit's [`logo/`](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/tree/main/logo) unchanged; never redraw, recolour or regenerate them. Write the name **Pick Your AI**, not "PickYour.AI" or "PickYourAI".
- **Accessibility:** light and dark themes, WCAG 2.2 AA contrast in both, a visible focus ring, and never colour alone for status.
- **Images:** follow the kit's [imagery rules](https://github.com/Pick-Your-AI/pick-your-ai-brand-kit/blob/main/imagery.md) and record provenance for every generated image.
- **Changes:** a new colour, font or logo variant starts as a Decision issue in the brand kit repository, not as a local edit. The `brand-check` CI job reports drift.
