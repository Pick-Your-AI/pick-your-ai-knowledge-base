# Start here

Download: [PDF](Pick-Your-AI-Start-Here.pdf) · [Word](Pick-Your-AI-Start-Here.docx) · [web page](Pick-Your-AI-Start-Here.html) (download and open in a browser)

*From Knowledge-Base.*

> Status as of 2026-12-04 (code checked) · Sources: all 24 Pick-Your-AI repos + the Dec 1 all-hands · Visibility: private-derived

**Pick Your AI** is a volunteer, open-source "PCPartPicker for AI". It helps people put together a complete AI stack (models, hardware, hosting, tools and apps) and check that the parts are compatible and what they cost. The team plans to form a nonprofit (likely around Q1 2027; it does not exist yet). It is aiming to demo working iPhone and Android apps at **CES, Jan 6–9 2027**.

This folder is the Knowledge Hub's plain-language map of the project. It summarizes and links to the original docs; it does not replace them. See [CONVENTIONS.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/CONVENTIONS.md).

## Where to go

| If you want to… | Read |
|---|---|
| Know who leads what | [people-and-owners/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/people-and-owners/README.md) |
| See what was decided | [decisions/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/decisions/README.md) · [Dec 1 all-hands](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/decisions/2026-12-02-all-hands.md) |
| Catch up on meetings | [meetings/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/meetings/README.md) · weekly, Tuesdays 7 PM ET on Discord |
| Plan for CES | [events/ces-2027.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/events/ces-2027.md) |
| Understand how the product is built | [product/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/product/README.md): data contract, pipeline, schema, website, hardware |
| Help with the phone apps | [mobile/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/mobile/README.md) · [CES demo gap](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/mobile/ces-demo-gap.md) |
| Know what the catalog covers | [catalog/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/catalog/README.md) · [evidence rules](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/catalog/evidence-rules.md) |
| Follow money and the nonprofit | [funding/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/funding/README.md) |
| Start contributing | [community/how-to-contribute.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/community/how-to-contribute.md) · [communication](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/community/communication.md) |
| Find a specific original doc | [CONTENT-MAP.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/CONTENT-MAP.md) |
| Decode jargon | [glossary.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/glossary.md) |
| Check whether the docs match the code | [Docs vs code audit, 2026-12-04](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_Documents2CodeAudit/README.md) |

## The state of things, in short

- **The docs are rigorous but written for maintainers and AI agents.** They are heavy on process and light on newcomer guidance, and most were last updated in mid-to-late October 2026.
- **Product:** the shared data contract (v1) is frozen. The website is a preview running on synthetic data. The ingestion pipeline, database and API are planned but not built. The schema, hardware, data-quality and voice-builder repos are new scaffolds. → [product/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/product/README.md)
- **Mobile:** neither app has a signed, installable build. Both run only on sample data, and no CES plan exists in the repos. → [mobile/ces-demo-gap.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/mobile/ces-demo-gap.md)
- **Catalog:** the research repo has 124 component proposals, all unverified. The applications, datasets and papers directories have essentially no published entries yet. → [catalog/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/catalog/README.md)
- **Funding:** no grant has been submitted yet (still true in the 2026-11-01 status file and the data). Sponsor tiers were floated but not decided, and the nonprofit is not formed. → [funding/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/funding/README.md)
- **Leaderboard:** real read-only GitHub collectors exist but have no credentials connected; tests use synthetic data. A hosting design (DigitalOcean, `leaderboard.pickyour.ai`) is adopted but nothing is provisioned. 7 of the 98 metrics have no code, and nothing tracks tokens or cost. → [community/leaderboard.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/community/leaderboard.md)
- **Code check (2026-12-04):** the code mostly matches its own technical docs; the drift is in status lines and counts. → [Docs vs code audit](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_Documents2CodeAudit/README.md)
- **The Dec 1 decisions are not written down in any repo yet.** They are recorded here only.

## Open problems found in the Dec 3 review and the Dec 4 code check

Things to raise with owners. Nothing here has been changed in the repos.

1. **The raw all-hands transcript is publicly reachable** through a removed commit in the public website repo. An org admin should ask GitHub Support to purge it.
2. **The Security link in 9 public repos' nav bars 404s.** The org `.github` repo has no `SECURITY.md`.
3. **Public READMEs link private `internal-discussion` issues** (schema #19, voice-builder #44), and a real work email is committed in 7 files of `ai-usage-ledger-skill`. That tool's standalone scanner also records prompt text by default. → [community/ai-usage-ledger.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/community/ai-usage-ledger.md)
4. **GitHub Discussions are enabled on only 3 repos** (android, education, internal-discussion), although "suggestions go in Discussions" was agreed.
5. **Database and API ownership is described three different ways** across the pipeline, schema and website docs. → [product/](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/product/README.md)
6. **Some docs have gone stale:** research still points to the old `pickyour.ai` mobile issues, the website's roster predates the Dec 1 leads, and the papers and applications READMEs lag behind their own repos.
7. **The Knowledge Hub has no owner or task** in the Dec 1 action items.
8. **The public `Knowledge-Base` repo already holds a synced copy of this folder** (commit "Dec 04 Sync"), including the pages marked private-derived. Decide whether that is intended.
9. **The leaderboard's private collector cache can keep some emails** (for example release taggers). Nothing is published; fix before launch. → [community/leaderboard.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/community/leaderboard.md)

## Keeping this current

The originals change. When you update a page, change its status date and check the originals it links to. The sync in `~/work/kimi-desk/pickai-viz` keeps the clones current. Turn off any Obsidian formatter in this vault, or it will rewrite the clones and block sync.

---

Copy of [_MeMyselfandI/START-HERE.md](https://github.com/Pick-Your-AI/Knowledge-Base/blob/main/_MeMyselfandI/START-HERE.md) in `Knowledge-Base`, version `de48464`. The original is the official version.
