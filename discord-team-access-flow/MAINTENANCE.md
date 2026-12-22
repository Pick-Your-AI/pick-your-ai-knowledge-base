# Discord team access flow — maintenance record

Contributor-facing log for keeping `discord-team-access-flow/` aligned with member-facing changes in the Discord bridge. Private repository names, internal URLs, and credentials are omitted from this public record.

## Baseline

| Field | Value |
|----|----|
| Last reviewed bridge documentation date | `2026-12-14` (recorded in [`README.md`](README.md)) |
| Latest Knowledge Base sync commit | `62f47c5` ([PR #141](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/141), owner-managed restricted project access) |
| Review trigger | Every member-facing Discord bridge change |
| Backstop cadence | Monthly catch-up on the first Monday of each month |

## Affected guide sections and tracked updates

| Area | Guide sections (`README.md` / `team-access-flow.html`) | Status & links |
|----|----|----|
| Restricted projects (`/restricted`) | `Restricted projects` | Merged in [PR #141](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/141) |
| Reminder controls & pickers | `Messages from the bot` / walkthrough reminder controls | Open in [PR #82](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/82) |
| Member FAQ | `README.md` FAQ | Open in [PR #92](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/92) |
| Sub-teams | `Joining a team` / `Volunteering to maintain or lead` | Open in [PR #106](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/106) |
| Five-file rebuild & parity check | `README.md`, `team-access-flow.html`, `.html`, `.pdf`, `.docx` | Tracked in [issue #117](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/117) |

## Who picks up the review

Follow the routing in [`AGENTS.md`](../AGENTS.md) and entry `1439241566` in the organization [routing policy](https://github.com/Pick-Your-AI/.github/blob/main/governance/escalation-policy.json):

1. [Organization Maintainers](https://github.com/orgs/Pick-Your-AI/teams/organization-maintainers) and its GitHub team maintainers.
2. [Review Leads](https://github.com/orgs/Pick-Your-AI/teams/review-leads) (proposed, pending acceptance), using the [approved interim fallback](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/DECISIONS.md#interim-fallbacks) when vacant.
3. Escalation fallback: `CompleteDotTech`, per the [escalation guide](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/ESCALATION.md).

## Reconciliation procedure

Aligned with the Knowledge Base integrity practices in [issue #76](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/76):

1. Compare merged member-facing changes in the Discord bridge since the last recorded review date.
2. Search existing open issues and pull requests in `pick-your-ai-knowledge-base` before opening any new issue.
3. Create or link only uncovered work; never file duplicate issues for changes already tracked.
4. Append a row to the review log below for every review, even when no guide edit is needed, and carry forward any unresolved tasks.

## Review log

| Review date | Scope checked | Outcome | Unresolved tasks preserved |
|----|----|----|----|
| `2026-12-18` | Missed-change check against `2026-12-14` bridge docs | Caught restricted project access and pending updates; linked existing [PR #141](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/141), [PR #82](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/82), [PR #92](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/92), and [PR #106](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/106) with zero duplicate issues | [Issue #117](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/117) (five-file rebuild and check) |
| `2026-12-22` | Repeat review of merged changes and open Knowledge Base PRs | No new uncovered member-facing changes since `62f47c5`; no guide edit needed; zero duplicate issues opened | [Issue #117](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/issues/117), [PR #82](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/82), [PR #92](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/92), [PR #106](https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base/pull/106) |
