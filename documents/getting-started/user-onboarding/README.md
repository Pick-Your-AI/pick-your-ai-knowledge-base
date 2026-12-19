# User onboarding

Download: [PDF](Pick-Your-AI-User-Onboarding.pdf) · [Word](Pick-Your-AI-User-Onboarding.docx) · [web page](Pick-Your-AI-User-Onboarding.html) (download and open in a browser)

*From Knowledge-Base. Original title: Start Here — Pick Up That Human!*

## Welcome: Pick Your Next Step

"Pick up that human!" means meeting people where they are. You do not have to adopt AI, learn to code, or join a working team just to explore Pick Your AI. You can read, compare ideas, suggest clearer wording, try one bounded task, or conclude that AI is unnecessary for what you are doing — every one of those is a valid outcome.

Exploring Pick Your AI and contributing to a repository are two independent choices. Neither requires the other.

## Know What You Are Looking At

Pick Your AI builds an open-source, component-level AI stack builder for comparing architectures, compatibility, runtime requirements, and costs. Keep these boundaries in mind as you browse:

- **Synthetic preview data:** Current components, prices, and compatibility results on `pickyour.ai` (`pick-your-ai-website`) are **synthetic demonstration data**, not live purchasing advice or validated compatibility verdicts.
- **Notes vs admitted records:** Exploratory notes (such as `research/notes/` in `pick-your-ai-applications`) keep unknowns explicit and are not admitted or publication-approved records.
- **No blanket promises:** Never state capabilities, prices, compatibility, legal recognition, or response times as facts unless verified by cited repository evidence.

Ask four plain questions before adopting or recommending any tool:
1. *Does this help with my task?*
2. *Where would my data go?*
3. *How can I independently verify the output?*
4. *What does it cost in money, setup, and maintenance?*

## No-Code Route (Read, Review, Draft)

You do not need local Git, Node, or Python tools to browse or draft documentation feedback:

1. **Choose a repository** from the map below and read its `README.md` and `CONTRIBUTING.md`.
2. **Read existing issues first.** Check current assignees, status, blockers, and recent comments before proposing anything new.
3. **Pick one bounded outcome** (such as clarifying a confusing sentence, flagging a missing prerequisite, or structuring existing public links). Avoid broad "improve everything" goals.
4. **Draft offline and keep public text clean.** Note which exact file/section you read, what change you suggest, and what remains unknown. Never paste personal details, secrets, applicant records, or unverified claims.
5. **Use an allowed public route** once scope is confirmed by the receiving maintainer or issue assignee (a GitHub account is needed only when submitting a comment or PR).

### Public-Safe Sample Comment

> I read `README.md` (Preview Status and Quick Start). Would a two-sentence note distinguishing preview browsing from local Node development fit within this issue's scope while keeping the synthetic-data notice visible? I have not verified live pricing or run the local E2E suite yet. Let me know if anyone is already covering this.

## Beginner-Developer Route (Start Small Only Where Supported)

1. Read the target repository's `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, and `SUPPORT.md` before installing dependencies.
2. Confirm an open, unblocked issue or scoped starter task with its assignee/maintainer.
3. Prefer a small documentation improvement or a focused test over modifying schemas, contracts, generated files, deployment configs, or live integrations.
4. Run the repository's documented offline checks (using synthetic fixtures only) and report the exact commands run, outcomes observed, and any remaining unknowns.

## Repository Entry Points (Verified 2026-12-09 Against Current `main`)

| Repository | Purpose | Entry Path & Current Checks | Important Caveats |
| --- | --- | --- | --- |
| `pick-your-ai-education` | Learning paths, tutorials, workshops, and contributor onboarding | Start with `README.md` and `pilots/ces-2027/first-education-pilot.md` | Organization governance requires owner bootstrap before publishing new branches/onboarding entrypoints. |
| `pick-your-ai-website` | Static React/TypeScript web preview (`https://pickyour.ai`) | `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `SUPPORT.md`; Node 22+ & Playwright (`npm ci`, `npm run lint`, `npm run typecheck`, `npm test`, `npm run test:e2e`) | Current catalog/prices/compatibility are synthetic demo data. Merges to `main` can trigger deployment; non-author approval & `ci-required` apply. |
| `pick-your-ai-applications` | Source-linked research & delivery backlog for AI applications directory | `README.md`, `CONTRIBUTING.md`, `SUPPORT.md`; `research/notes/` (`scripts/validate_applications.py`, `scripts/validate_planning.py`) | Product research has not started; zero admitted product records. Follow existing assignees and Project #10 gates. |
| `pick-your-ai-market` | Customer demand, market validation, and competitive intelligence docs | `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/question.md` | Documentation/research workflow tied to Project #2 and Research #47; does not authorize outreach, spending, or product claims. |
| `pick-your-ai-voice-builder` | Local Node 22+ voice-driven stack picker prototype (lead `lmvdz`) | `README.md`, `AGENTS.md`, `docs/`, `app/`, `worker/`, `contracts/v1/`; `npm ci`, `npm run check`, `npm run lint` | Prototype already lives in `app/` (migrated from website PR #365). Paid `npm run eval` requires API keys; keep local recordings (`app/sessions/`) private. |
| `pick-your-ai-volunteers` | Public community & volunteer coordination hub | `README.md`, `CONTRIBUTING.md`, `AGENTS.md`, `docs/volunteer-guide.md`, `docs/opportunities.md`; Python 3.12 (`scripts/validate.py`, `unittest`) | A volunteer project that is being set up as a non-profit. Recruiting capacity unconfirmed; keep personal availability/contact details private. |

## Safety Checklist for Public Contributions

- Use public sources, blank templates, or explicitly labeled synthetic examples.
- Omit passwords, API keys, local machine paths, private member rosters, voice recordings, and personal applicant stories.
- Mark unverified facts as `unknown` or `not tested` rather than filling gaps from memory.

---

Copy of [documents/sources/user-onboarding.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/documents/sources/user-onboarding.md) in `Knowledge-Base`, version `e6f027b`. The original is the official version.
