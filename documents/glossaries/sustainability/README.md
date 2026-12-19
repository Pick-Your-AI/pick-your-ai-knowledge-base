# Sustainability glossary

Download: [PDF](Pick-Your-AI-Sustainability-Glossary.pdf) · [Word](Pick-Your-AI-Sustainability-Glossary.docx) · [web page](Pick-Your-AI-Sustainability-Glossary.html) (download and open in a browser)

*From pick-your-ai-sustainability. Original title: Glossary*

Draft. No term here is frozen. The hand-back copy is `vocab/pick-your-ai-sustainability.yaml` in [Knowledge-Base](https://github.com/Pick-Your-AI/Knowledge-Base).

Basis: **defined** = this repository states the meaning; **named** = the word is used without a definition; **planned** = appears only in open work; **extracted** = read from a field or file name. Seed IDs carry the Knowledge-Base definition.

| Term | ID | Upper class | Definition | Basis | Source |
| --- | --- | --- | --- | --- | --- |
| opportunity | `term.funding.opportunity` | `upper.Offering` | One distinct funding, credit, hardware or service program or channel recorded in the register. A record is not an offer, a qualified application or support received. | defined | `data/README.md:3` |
| opportunity_id | `term.funding.opportunity_id` | `upper.Identifier` | Non-empty string that identifies one program or channel record in the register. | defined | `data/opportunities.schema.json:48` |
| owning_research_key | `term.funding.owning_research_key` | `upper.Identifier` | Key matching ^E[0-9]{2}-[0-9]{2}[A-Z]?$ that connects a record to the GitHub research work owning it. Several records may share one key. | defined | `data/README.md:5` |
| provider | `term.funding.provider` | `upper.Role` | The organization that runs the program in a record. Recording it claims no sponsor relationship. Not a model or API provider. | extracted | `data/opportunities.schema.json:208` |
| eligibility finding | `term.funding.eligibility` | `upper.Status` | Result of the eligibility gate for one applicant and program on one route: Unknown, Not Verified, Conditionally Eligible, Eligible or Ineligible. | defined | `docs/scoring-and-qualification.md:7` |
| applicant route | `term.funding.applicant_route` | `upper.Scope` | The applicant basis a finding applies to, assessed separately: Present community (Current), Fiscal-sponsored project, or Independently recognized 501(c)(3). | defined | `docs/workflow-and-authorization.md:60` |
| application gate | `term.funding.application_gate` | `upper.Rule` | The condition recorded on an opportunity that must be cleared before applying. | extracted | `data/opportunities.schema.json:232` |
| work status | `term.status.work` | `upper.Status` | Delivery state of a GitHub Project issue: Backlog, Ready, In Progress, In Review, Blocked, Done, or Not Pursuing. The current opportunity register uses Blocked, Done, and Ready in `work_status`. Opportunity lifecycle and disposition are separate fields. | defined | `docs/workflow-and-authorization.md:11` |
| opportunity stage | `term.status.opportunity_stage` | `upper.Status` | Support lifecycle of an opportunity: Discovered, Verified, Qualified, Preparing, Submitted, Awarded, Declined, Activated or Reporting. The Project field also allows Not applicable. | defined | `docs/workflow-and-authorization.md:11` |
| Verified | `term.funding.verified` | `upper.Status` | Opportunity stage reached when program, intake and terms research is independently accepted at an exact revision. It is not applicant qualification. | defined | `docs/operations-and-reporting.md:40` |
| Qualified | `term.funding.qualified` | `upper.Status` | Opportunity stage reached with an attributable decision for a specific recipient and route, covering eligible use, capacity, restrictions and defensible value and effort inputs. | defined | `docs/operations-and-reporting.md:41` |
| Awarded | `term.funding.awarded` | `upper.Status` | Opportunity stage reached on an actual provider decision for the identified applicant, program and round. Not terms acceptance, receipt or usable funds. | defined | `docs/operations-and-reporting.md:44` |
| Activated | `term.funding.activated` | `upper.Status` | Opportunity stage reached when accepted terms plus confirmed usable access, reconciled receipt or accepted delivery exist for the identified benefit. | defined | `docs/operations-and-reporting.md:46` |
| Not Pursuing | `term.funding.not_pursuing` | `upper.Status` | The project's own disposition not to pursue (ineligible, misaligned, expired, too restrictive or too costly). Not a provider decline. | defined | `docs/scoring-and-qualification.md:34` |
| priority | `term.funding.priority` | `upper.Classification` | The opportunity register's priority field accepts P0 through P3. The priority rules also define the separate Not Pursuing disposition. Foundational tasks can have a priority with no applicable score. No numerical score threshold determines priority. | defined | `docs/scoring-and-qualification.md:26` |
| score | `term.funding.score_total` | `upper.Measurement` | Total out of 100, given only to potentially viable opportunities after the eligibility gate; the weighted sum of eight criterion ratings. Null when a factor cannot be defended. | defined | `docs/scoring-and-qualification.md:9` |
| criterion rating | `term.funding.criterion_rating` | `upper.Measurement` | Evidence-based ordinal rating from 0 (weakest) to 5 (strongest) for one scoring criterion; contributes weight x rating / 5. For effort and risk, higher means less burden or better control. | defined | `docs/scoring-and-qualification.md:22` |
| estimated usable value | `term.funding.estimated_usable_value` | `upper.Measurement` | Nullable number on a record for the value the project could actually use. Headline amounts are not usable value. | defined | `docs/scoring-and-qualification.md:24` |
| credit face value | `term.funding.face_value` | `upper.Measurement` | The advertised amount of a credit or award. Not income, received cash or avoided cost. | defined | `docs/funding/needs-assessment.md:34` |
| avoided cost | `term.funding.avoided_cost` | `upper.Measurement` | Cost not incurred, requiring an accepted workload, actual eligible coverage and evidence that the same resource would otherwise have been bought. Estimated and realized are labelled separately. | defined | `docs/operations-and-reporting.md:87` |
| cash (restricted and unrestricted) | `term.funding.cash` | `upper.Measurement` | Actual receipts and payments with currency, custodian and purpose. Unpaid awards, credits, loans of assets and service estimates are never added to it. | defined | `docs/operations-and-reporting.md:84` |
| Unknown | `term.status.unknown` | `upper.Status` | Evidence is empty or not established. It is never zero; zero is used only when explicitly evidenced. | defined | `docs/operations-and-reporting.md:80` |
| evidence class | `term.funding.evidence_class` | `upper.Classification` | How a cost or need figure is grounded: actual expense, proposed spend, donated service or resource, documented no-cost capability, observed capability, or unmeasured need. | defined | `docs/funding/needs-assessment.md:21` |
| source review status | `term.funding.source_review_status` | `upper.Status` | Free-text field describing source consistency of a record. Separate from applicant qualification and from findings acceptance. | defined | `data/README.md:36` |
| obligation | `term.funding.obligation` | `upper.Rule` | One stable record per actual agreement clause or required output, linked to the exact agreement and benefit. | defined | `docs/operations-and-reporting.md:94` |
| sponsor influence | `term.funding.sponsor_influence` | `upper.Rule` | Terms affecting publication, ranking, compatibility, competing vendors or editorial control. Draft indicator definition. | defined | `docs/risk-indicators.md:12` |

---

Copy of [GLOSSARY.md](https://github.com/Pick-Your-AI/pick-your-ai-sustainability/blob/main/GLOSSARY.md) in `pick-your-ai-sustainability`, version `054abb7`. The original is the official version.
