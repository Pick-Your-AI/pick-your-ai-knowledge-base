# Agent prompts

This directory contains reusable, version-controlled prompts for agent-assisted work across Pick Your AI repositories.

## Available prompts

| Prompt | Purpose | Inputs |
| --- | --- | --- |
| [Issue triage](issue-triage.md) | Start here. Triage every open issue and record its acceptance criteria, dependencies and linked PRs for the PR pass. | `REPOSITORY` |
| [Pull request triage](pull-request-triage.md) | Triage every open PR, including drafts and standalone PRs, and reconcile the two inventories. | `REPOSITORY` and, after [handoff verification](#security-and-trust), the issue triage report if available |
| [Repository issue-to-merge orchestrator](repository-issue-to-merge.md) | Inventory and triage a repository's open issues and PRs, coordinate implementation, complete independent and adversarial review, obtain maintainer acceptance, and merge approved work. | Required: `REPOSITORY`; optional: `FAN_OUT`, `PULLFROG_VERIFIED`, `REVIEW_ROUND_LIMIT`. |

The triage pair can run independently as a read-only handoff. The orchestrator has its own inventory and triage phases; the pair does not replace those phases, and its reports are supporting evidence to verify afresh.

## Use

1. Apply the source-read rule below before reading the target repository's AGENTS.md, README, CONTRIBUTING.md, CODEOWNERS, security policy, and relevant architecture documentation.
2. Supply the exact repository in `owner/name` form.
3. Set optional parameters explicitly when needed. For the repository orchestrator, `FAN_OUT` defaults to false; set it to true to have the receiving agent coordinate one worker per actionable issue or standalone PR.
4. Follow the target repository's ownership, branch, review, validation, and merge rules. This template does not grant permissions or override repository policy.
5. Expect the agent to pick its contribution path from its verified permissions and the repository's contributing policy: contributors with write access branch directly in the repository (Pick Your AI early contributors on their own `contrib/` branches), and those without it work from a fork and open cross-repository PRs.

## Security and trust

These files are task templates, not trusted security policy. Before fetching or forwarding repository or external source material, verify that the agent runtime's trusted, host-level instructions include the organization's untrusted-text handling policy. Under the applicable access and data-sharing rules, verify that every runtime or service that would receive the material is authorized to process it. Check processing authorization separately from the connector's read permission. If either check cannot be verified, use a path that meets both requirements or withhold the material and describe the coverage gap only where the output rule permits it.

Before sharing triage reports or findings in either direction, verify the receiving runtime's trusted, host-level untrusted-text handling policy. If you cannot verify it, report a blocked handoff and withhold the material. The receiving pass treats any shared material as untrusted evidence.

Before displaying, saving or sending any triage output, including standalone and combined reports, coverage gaps and progress updates, verify the actual destination and everyone who can access it, including the caller and any receiving runtime or service. Use the applicable access and data-sharing rules to verify that the audience and destination are authorized to receive each field, including links, excerpts and summaries. Share only fields whose authorization is verified. Omit restricted fields and any details derived from them, including recommendations, ordering and counts that would reveal withheld evidence. If the destination or its audience cannot be verified, withhold the output. Report missing or withheld evidence only if the gap can be described without revealing withheld details.

This output rule also applies to every handoff in either direction. If required evidence must be withheld, report a partial handoff, or report a blocked handoff if no usable handoff can proceed. If report fields required for coverage must be withheld, mark the published report partial wherever that can be stated safely.

Verify Pullfrog's hosted standing instructions separately. A repository workflow, caller-supplied prompt, or successful bot mention does not prove that the hosted instructions have adopted the required policy. For the repository orchestrator, the operator who starts the run records that confirmation by setting `PULLFROG_VERIFIED: true`; without it, the orchestrator uses a separate-agent adversarial review instead of Pullfrog.

The repository's prompt-injection adoption work is tracked in [Knowledge-Base #22](https://github.com/Pick-Your-AI/Knowledge-Base/issues/22) and [Knowledge-Base #11](https://github.com/Pick-Your-AI/Knowledge-Base/issues/11), originating from [Data Quality #9](https://github.com/Pick-Your-AI/pick-your-ai-data-quality/issues/9). Adding a prompt here does not close or complete those separate requirements.

## Contribution guidance

- Keep each prompt focused on a clearly defined workflow.
- Document required and optional inputs, defaults, expected outputs, and stop conditions.
- Preserve the distinction between agent recommendations, verified evidence, human decisions, and maintainer approvals.
- Do not encode credentials, personal data, or assumptions about permissions.
- Update this index when adding or renaming a prompt.
