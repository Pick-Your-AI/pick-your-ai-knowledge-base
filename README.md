<!-- showcase:banner:start -->
<p align="center">
  <img src="docs/images/banner.png" alt="pick-your-ai-knowledge-base by Pick Your AI" width="100%">
</p>
<!-- showcase:banner:end -->

<!-- showcase:nav:start -->
**Pick Your AI** · [All repositories](https://github.com/Pick-Your-AI) · [Contributing](https://github.com/Pick-Your-AI/.github/blob/main/CONTRIBUTING.md) · [Security](https://github.com/Pick-Your-AI/.github/blob/main/SECURITY.md)
<!-- showcase:nav:end -->

<div align="center">

# Pick Your AI Knowledge Base

<!-- showcase:badges:start -->
![Language HTML](https://img.shields.io/badge/language-HTML-115E59)
![Type Workspace](https://img.shields.io/badge/type-Workspace-0F766E)
![License MIT](https://img.shields.io/badge/license-MIT-115E59)
<!-- showcase:badges:end -->

<!-- showcase:tagline:start -->
**Collect proposed documentation structures and shared reference notes for the Pick Your AI project.**
<!-- showcase:tagline:end -->

</div>

---

## About

The shared reference library for **Pick Your AI** (a volunteer project that is being set up as a non-profit). This repository collects branded multi-format copies of standard organization documents, the shared concept dictionary and per-repository vocabulary hand-backs, contributor and maintainer guides, version-controlled agent prompt templates, and community visual assets.

> [!NOTE]
> **Source-of-truth boundary.** Branded copies under [`documents/`](documents/README.md) are generated for distribution in Markdown, PDF, Word (`.docx`), and standalone web page (`.html`) formats; each original document stays authoritative in its owning repository.

### Repository directory

| Section | Path | Contents |
| --- | --- | --- |
| Branded standard documents | [`documents/`](documents/README.md) | 16 categories of multi-format (Markdown, PDF, `.docx`, HTML) copies of Pick Your AI policies, charters, methods, glossaries, roadmaps, runbooks, templates, and operations guides |
| Best-practices guides | [`best-practices/`](best-practices/README.md) | Organization-wide contributor, maintainer, and team lead guides (Markdown, PDF, `.docx`, HTML) |
| Concept dictionary | [`dictionary/`](dictionary/README.md) | Shared upper-ontology classes (`upper.json`), controlled terms (`terms.json`), and roadmap tracking (`epics.json`), licensed CC0-1.0 |
| Vocabulary hand-backs | [`vocab/`](vocab/) | Per-repository vocabulary hand-back YAML files and [`_template.yaml`](vocab/_template.yaml), gated by CODEOWNERS |
| Agent prompt templates | [`prompts/`](prompts/README.md) | Reusable, version-controlled agent workflow prompts with explicit untrusted-text security boundaries |
| Community assets | [`assets/discord-backdrop/`](assets/discord-backdrop/README.md) | Pick Your AI dark and light video call backdrops (standard and pre-flipped) plus generator script |
| Validation & tests | [`scripts/check_dictionary.py`](scripts/check_dictionary.py) · [`tests/`](tests/) | Dictionary lifecycle, ambiguous bare-label, and hand-back CODEOWNERS verification |

## Install

Use Python 3.12 or later and install PyYAML in a virtual environment for dictionary and hand-back validation. On Debian or Ubuntu, install the `python3-venv` package if your Python is missing virtual environment support.

```bash
git clone https://github.com/Pick-Your-AI/pick-your-ai-knowledge-base.git
cd pick-your-ai-knowledge-base
python3 -m venv .venv
.venv/bin/python -m pip install pyyaml
```

On Windows, create the environment with `py -3 -m venv .venv` and use `.\.venv\Scripts\python.exe` in place of `.venv/bin/python` for installation and Quick Start.

## Quick Start

Check frozen concepts against `origin/main` and verify vocabulary hand-back CODEOWNERS coverage locally.

```bash
.venv/bin/python scripts/check_dictionary.py --base origin/main
.venv/bin/python -m unittest discover -s tests -v
```

## Usage

### Branded document library (`documents/`)

Browse the full index in [`documents/README.md`](documents/README.md). Each entry links directly to readable Markdown, PDF, Word, and HTML editions alongside the authoritative source repository:

| Category | Directory | Scope |
| --- | --- | --- |
| Community & Getting Started | [`documents/community/`](documents/community/) · [`documents/getting-started/`](documents/getting-started/) | Contributing, Code of Conduct, Security, Support, Escalation, Naming Register, Start Here, Onboarding, Volunteer Guide |
| Policies & Governance | [`documents/policies/`](documents/policies/) · [`documents/charters-and-governance/`](documents/charters-and-governance/) | Nonprofit structure & controls drafts, recognition policy, repository charters, and editorial governance |
| Research Methods & Templates | [`documents/research-methods/`](documents/research-methods/) · [`documents/templates/`](documents/templates/) | Research, datasets, papers, applications, and sustainability methods and review templates |
| Glossaries & Roadmaps | [`documents/glossaries/`](documents/glossaries/) · [`documents/roadmaps/`](documents/roadmaps/) | Branded per-repository glossaries and roadmaps across the public Pick Your AI ecosystem |
| Operations & Runbooks | [`documents/operations/`](documents/operations/) · [`documents/website-operations/`](documents/website-operations/) · [`documents/catalog-pipeline-runbooks/`](documents/catalog-pipeline-runbooks/) · [`documents/asset-discovery-operations/`](documents/asset-discovery-operations/) | Deployment, backup/rollback, DNS/SSL, quarantine, monitoring, and troubleshooting runbooks |
| Product, Events, Volunteers & Funding | [`documents/product-information/`](documents/product-information/) · [`documents/events/`](documents/events/) · [`documents/volunteer-operations/`](documents/volunteer-operations/) · [`documents/funding-and-sponsorship/`](documents/funding-and-sponsorship/) | Product support/privacy notices, event briefs, volunteer operations, and grant/sponsorship kits |

### Guides

Each guide is also available as PDF, Word, and a web page:

- [Best practices](best-practices/README.md): for everyone.
- [Maintainer guide](best-practices/maintainers.md): for people who review and merge.
- [Lead guide](best-practices/leads.md): for people who run a team.
- [Discord team access flow](discord-team-access-flow/README.md): how to join, get onto a team, take on more and step back.
- [Discord reporting structure](discord-reporting-structure/README.md): who is told when a team member is missing from Discord.
- [Discord raid response](discord-raid-response/README.md): how mods spot a raid and pause invites or DMs with Security Actions.
- [Outreach workflows](outreach-workflows/README.md): how we approach companies, reporters and funders (proposed).
- [CES 2027 workflow](ces-2027-workflow/README.md): the dated plan for CES (proposed).

### Concept dictionary and vocabulary hand-backs

[`dictionary/README.md`](dictionary/README.md) governs how shared Pick Your AI concepts move from `draft` to `frozen` or `deprecated`. Public repositories submit vocabulary hand-backs under [`vocab/`](vocab/) with a matching `.github/CODEOWNERS` entry. The `dictionary-gate` workflow enforces lifecycle immutability and checks CODEOWNERS coverage.

### Agent prompts

Reusable, version-controlled [agent prompt templates](prompts/README.md) for repository workflows, including [repository issue-to-merge orchestration](prompts/repository-issue-to-merge.md). Prompts are task templates, not trusted security policy; verify host-level untrusted-text controls before running them against external content.

### Community assets

- [Discord video backdrops](assets/discord-backdrop/README.md): Pick Your AI backgrounds for video calls, dark and light, with versions for mirrored video.

## Development

Read [`AGENTS.md`](AGENTS.md) and [`dictionary/README.md`](dictionary/README.md) before modifying dictionary definitions, vocabulary hand-backs, or branded outputs.

The workflow files are in [`.github/workflows/`](.github/workflows/).

| Workflow | Purpose |
| --- | --- |
| `dictionary-gate.yml` | Validates dictionary structure, frozen concepts, and vocabulary hand-backs, including matching `CODEOWNERS` entries. Reports ambiguous bare labels. |
| `handback.yml` | Updates the tracker and epic checklists when a `handback: ready` submission lands on `main`. |
| `brand-check.yml` | Runs the Pick Your AI brand kit checks in `warn` mode. |
| `pullfrog.yml` | Runs the Pullfrog agent with a prompt supplied manually at dispatch. |
| `pullfrog-routine.yml` | Runs targeted specialist reviews for eligible pull requests, automatically or by manual dispatch. |
| `pullfrog-final.yml` | Runs a manually dispatched final merge review after CI and publishes the verdict as a check. |

## Notes

### Decisions and escalation

Ask in the issue or PR first. If a decision is stuck or nobody responds, follow the [organization escalation guide](https://github.com/Pick-Your-AI/.github/blob/main/docs/governance/ESCALATION.md) and this repository's routing entry in [AGENTS.md](AGENTS.md#decisions-and-escalation). Contributors join teams through the Pick Your AI Discord bot rather than direct invitation.

## License

Repository code and documentation are licensed under the MIT License; see [LICENSE](LICENSE). The shared concept dictionary in [`dictionary/`](dictionary/README.md) is dedicated under CC0-1.0.
