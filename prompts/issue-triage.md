# Issue triage

Triage every open issue in `REPOSITORY`. Supply the exact GitHub `owner/name`. Run this prompt first, then give its report to [Pull request triage](pull-request-triage.md). If PR triage already ran, use its findings to update the affected issue rows and reconcile the two reports.

## Build the issue inventory

1. Confirm the repository and read its default-branch triage and contribution guidance. Use its existing issue types, labels, priority scale and Project conventions. This pass produces a report. Apply metadata changes only when the caller has authorized them and repository policy permits them.
2. List every page of open issues, including unassigned, unlabeled and older items. If the endpoint also returns PRs, exclude those entries from the issue count. Record the repository, observation time, unique issue numbers and total.
3. For each issue, read the description, relevant discussion and current metadata. State the requested outcome and how someone can tell it is complete. If a criterion is missing or disputed, give the exact question that would unblock the work.
4. Check blockers, dependent issues, duplicate candidates, and linked or referenced PRs. Verify what each PR actually covers. An open PR can address only part of an issue, and a merged PR can leave acceptance criteria outstanding. Cite the relevant issue, change or discussion before recommending closure.

## Deliver the handoff

Produce one row per open issue. Include the issue link, intended outcome and acceptance criteria, current assignee and priority (or “unassigned” and “unset”), disposition, related issue and PR numbers, and one concrete next action. Name the person or role who can take that action when the evidence identifies them. Use the repository's statuses where available. For example, a blocked item should identify its dependency, and a duplicate candidate should link to the proposed canonical issue.

Order the next actions by recorded priority and dependency. Give independent items with no recorded priority equal standing unless you explain a proposed order. Keep recommendations distinguishable from recorded decisions.

Compare the final open-issue listing with the report by number. Reconcile additions, closures and reopened items observed during the pass. Report how many unique open issues have a row, any unreadable records or incomplete pages, and the observation time. Claim full coverage only when the sets match and every row has evidence and a next action. A verified empty queue is a valid result.

Hand the report to [Pull request triage](pull-request-triage.md) with the same `REPOSITORY`, even if there were zero open issues. Drafts and standalone PRs still need a pass of their own.
