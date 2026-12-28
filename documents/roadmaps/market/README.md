# Market roadmap

Download: [PDF](Pick-Your-AI-Market-Roadmap.pdf) · [Word](Pick-Your-AI-Market-Roadmap.docx) · [web page](Pick-Your-AI-Market-Roadmap.html) (download and open in a browser)

*From pick-your-ai-market. Original title: Market & Competitive Intelligence Roadmap (draft)*

Local milestones for `Pick-Your-AI/pick-your-ai-market`, grounded in open issues [`#4`](https://github.com/Pick-Your-AI/pick-your-ai-market/issues/4), [`#5`](https://github.com/Pick-Your-AI/pick-your-ai-market/issues/5), and [`#11`–`#15`](https://github.com/Pick-Your-AI/pick-your-ai-market/issues/11) where created. Status reflects documentation state only and does not assign ownership, accept research findings, or authorize outreach or deployment.

| Milestone | Status | Grounded issues | Completion evidence needed |
| --- | --- | --- | --- |
| Publish local index, glossary, roadmap, and `llms.txt` | `in_progress` | `#11`, `#12`, `#14`, `#15` | Maintainer review and merge of [INDEX.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/INDEX.md), [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/GLOSSARY.md), [ROADMAP.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/ROADMAP.md), and [llms.txt](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/llms.txt). |
| Confirm `CODEOWNERS` and vocabulary review gate | `planned` | `#13` | Confirm `@Pick-Your-AI/lead-maintainers-market-competitive-intelligence` acceptance, cross-repo write access on `Knowledge-Base`, and branch-protection enforcement for [.github/CODEOWNERS](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/.github/CODEOWNERS). |
| Complete CES 2027 exhibitor and session discovery shortlist | `planned` | `#4` | Reconcile public-source shortlist and route in [discovery-route.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/discovery-route.md) (including separate exhibitor locator work in `#16`) and obtain receiving-owner acceptance on handoffs. |
| Complete CES 2027 public-observation protocol and Research handoffs | `in_progress` | `#5` | Merged field card in [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md) supplies the shortlist with online fallbacks, the four-step public task, the `observation row` template and evidence classes, hypotheses `H1`–`H3` with neutral prompts and sample limits, and the proposed handoffs to `pick-your-ai-research#52` and `#49` under the `#63` consent and data-handling gate. Remaining: receiving-workstream acceptance of those handoffs. |
| Execute CES 2027 public-surface observation rows | `planned` | none yet | Record `observation row` entries per [public-observation.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/research/ces-2027/public-observation.md), one per product × task × surface, graded `observed`, `documented`, `vendor claim`, or `unknown`, with counts by task and evidence class plus attempted/unavailable totals. Any participant work remains gated on `pick-your-ai-research#63` acceptance of recruitment, consent, access, storage, retention/deletion, and aggregate-release controls. |
| Converge market glossary terms and select freezes in `Knowledge-Base` | `planned` | `#12`, `#14`, `Knowledge-Base#10` | Lead review of draft `term.market.*` / `term.evidence.*` IDs, upstream alignment with `pick-your-ai-research`, and transition of `vocab/pick-your-ai-market.yaml` from `handback: draft` to `ready` with explicit `freeze_request`. |
| Verify `llms.txt`, `AGENTS.md` SSOT reference, and injection inoculation | `planned` | `#15`, `Knowledge-Base#11`, `data-quality#9` | Update [AGENTS.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/AGENTS.md) post-consolidation to reference frozen `Knowledge-Base` SSOT and test adversarial text fixtures against any workflow/agent reading external market text. |

## Coordination notes

- **Knowledge-Base handback:** The paired `Knowledge-Base` file `vocab/pick-your-ai-market.yaml` remains `handback: draft` with `freeze_request: []` until lead maintainers review the local definitions and confirm ownership.
- **No ownership or enforcement claims:** Naming `@Pick-Your-AI/lead-maintainers-market-competitive-intelligence` in [.github/CODEOWNERS](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/.github/CODEOWNERS) scopes proposed review paths only; accepted operational ownership and GitHub branch-protection enforcement remain separate maintainer steps ([CONTRIBUTING.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/CONTRIBUTING.md#L38-L43)).
- **Existing CES PR boundary:** PR `#16` (`research/ces-2027/*`) merged on 2026-12-08, independent of this vocabulary foundation PR.

---

Copy of [ROADMAP.md](https://github.com/Pick-Your-AI/pick-your-ai-market/blob/main/ROADMAP.md) in `pick-your-ai-market`, version `6166a5d`. The original is the official version.
