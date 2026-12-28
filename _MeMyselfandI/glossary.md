# Glossary

> Status as of 2026-12-03 · Sources: all section pages · Visibility: private-derived

**Project and team**
- **All-hands**: a meeting of every member. The first was Tuesday Dec 1, 2026; its files are dated 2026-12-02.
- **CT**: CompleteTech, the project coordinator and meeting chair.
- **Action items page**: the shareable page from a meeting that lists every task with its lead and helpers.
- **Lead**: the person who owns a task, marked `*` in the action items. Everyone else on the task helps.
- **Secretary**: the meeting note-taker, currently hasselnuts (hassle).
- **Who-we-are page**: a planned, opt-in page listing members' backgrounds and expertise.
- **Reshare pipeline**: each video is posted once on the official accounts, and every volunteer reshares that original post. For the CES teaser, volunteers can choose whether to reshare the original post.
- **Early contributor**: a member who may push `contrib/<login>/<topic>` branches but not merge.
- **MVP**: the minimum working iPhone and Android demo the team wants to show at CES.

**Product and data**
- **Contract v1 (frozen v1)**: the shared data format (v1.0.0) in `pick-your-ai-research/contracts/v1` that the website and both apps read. Changes go through research issue #40.
- **T0–T6**: the seven tiers of an AI stack and the matching research workstreams, from requirements (T0) to operations (T6). T3–T5 are optional.
- **Component kind**: one of the 29 part types in the contract, such as `model` or `accelerator`.
- **Catalog snapshot**: a fixed, versioned release of the catalog that builds are pinned to.
- **Pipeline draft contract**: `catalog-pipeline-draft-0.1.0`, the pipeline's own broader record format.
- **planner-api**: a planned API server folder in the website repo. It has not been built.
- **Synthetic / fixture data**: made-up sample data. The website preview, both apps and leaderboard tests use only this.
- **Diagnostic preview**: Android's opt-in test app (`:preview`), which runs on bundled sample data.
- **Guest-local**: the first-release scope for the apps: no account, and data stays on the device.
- **Project 4 / Project 5**: the GitHub delivery boards for Android and iOS.
- **IOS-XX.YY**: an iOS planning ID (epic.work package), not an issue number.

**Evidence and review**
- **Unknown vs Unsupported**: an unchecked fact is *Unknown*. *Unsupported* needs checked evidence that something does not work. Unknown is never treated as compatible.
- **Source-checked**: a claim read against its cited source, with the date it was accessed.
- **Verified**: a claim reproduced or independently confirmed. Vendor docs alone never count.
- **Withheld**: kept out of the production release, though still public in git.
- **Publication gate**: the separate rights, independent-review and consumer-acceptance check a record must pass before it is published.
- **Acceptance criterion**: the unit of progress in the mobile repos (Android: 54 of 441 done as of Oct 20).
- **Receiving review**: the required review of a delivered item. It is often done by an AI agent, not a second person.
- **Research #509**: the routing issue that spun the applications, datasets and papers repos out of research.

**Funding**
- **501(c)(3)**: the US tax-exempt charity status the project intends to seek. It does not have it yet.
- **Fiscal sponsor**: an existing charity that could host the project and handle its money. SPI, OSC and SFC were studied.
- **M04 bounded acknowledgment**: a draft sponsor model that gives a factual name or logo listing for a fixed term, with no influence on results.
- **Funding pipeline stages**: Discovered → Verified → Qualified → Preparing → Submitted → Awarded → Activated.
- **PickYour.AI Credits**: the proposed name for the contributor leaderboard.
- **API-equivalent cost**: the AI usage ledger's estimate of what token usage would cost at API prices. It is not an invoice.
