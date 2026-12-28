# Intake ledger

A permanent disposition record for material taken in from other repositories. It lives outside the removable intake folders.

`pick-your-ai-research.json` has one row per research branch, keyed by `source_revision` (the branch tip commit):

| field | meaning |
|---|---|
| `source_repo`, `source_revision`, `fork_point`, `branch` | where the material came from |
| `commit_authors`, `pr_authors`, `prs` | attribution |
| `license`, `permissions_note` | rights the material came in under |
| `intake_path`, `research_archive_path` | where the copies are while the material is pending |
| `disposition` | `pending-lead-decision`, `processed`, `rejected` or `kept-in-research` |
| `destination`, `decided_by`, `decision_link` | the accepted result and who decided it |

**Retention decision:** not recorded yet. The leads add the link here.
