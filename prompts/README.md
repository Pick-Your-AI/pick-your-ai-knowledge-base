# Agent prompts

This directory contains reusable, version-controlled prompts for agent-assisted work across Pick Your AI repositories.

## Available prompts

| Prompt | Purpose | Inputs |
| --- | --- | --- |
| [Repository issue-to-merge orchestrator](repository-issue-to-merge.md) | Inventory and triage a repository's open issues and PRs, coordinate implementation, complete independent and adversarial review, obtain maintainer acceptance, and merge approved work. | Required: `REPOSITORY`; optional: `FAN_OUT`, `PULLFROG_VERIFIED`, `REVIEW_ROUND_LIMIT`. |
| [Repository name alignment](repository-name-alignment.md) | Check a repository's GitHub name against the organization naming register, find stale references, and optionally correct them. | Required: `REPOSITORY`; optional: `MODE`, `REPOSITORY_ID`. |

## Use

1. Verify the runtime's trusted instructions under [Security and trust](#security-and-trust) before reading the target repository's AGENTS.md, README, CONTRIBUTING.md, CODEOWNERS, security policy, and relevant architecture documentation.
2. Supply the exact repository in `owner/name` form.
3. Set optional parameters explicitly when needed. For the repository orchestrator, `FAN_OUT` defaults to false; set it to true to have the receiving agent coordinate one worker per actionable issue or standalone PR.
4. Follow the target repository's ownership, branch, review, validation, and merge rules. For repository name alignment, limit audit validation to static inspection, read-only lookups and existing CI results. Before making a fix, verify the applicable rules against trusted organization policy and effective GitHub repository settings. This template does not grant permissions or override repository policy.
5. Expect the agent to pick its contribution path from its verified permissions and the repository's contributing policy. Contributors with write access branch directly in the repository (Pick Your AI early contributors on their own `contrib/` branches). Others use a permitted fork and open cross-repository PRs. For name alignment, publish only when the repository identity and automatic delivery controls in the [fix workflow](repository-name-alignment.md#fix-workflow) can be verified.

## Security and trust

These files are task templates, not trusted security policy. Before using a prompt that reads repository-controlled or external content, verify that the agent runtime's trusted, host-level instructions enforce the organization's general untrusted-text handling requirements.

This is especially important for Pullfrog: its hosted standing instructions must be confirmed separately. A repository workflow, caller-supplied prompt, or successful bot mention does not prove that the hosted instructions have adopted the required policy. For the repository orchestrator, the operator who starts the run records that confirmation by setting `PULLFROG_VERIFIED: true`; without it, the orchestrator uses a separate-agent adversarial review instead of Pullfrog.

The repository's prompt-injection adoption work is tracked in [Knowledge-Base #22](https://github.com/Pick-Your-AI/Knowledge-Base/issues/22) and [Knowledge-Base #11](https://github.com/Pick-Your-AI/Knowledge-Base/issues/11), originating from [Data Quality #9](https://github.com/Pick-Your-AI/pick-your-ai-data-quality/issues/9). Adding a prompt here does not close or complete those separate requirements.

## Contribution guidance

- Keep each prompt focused on a clearly defined workflow.
- Document required and optional inputs, defaults, expected outputs, and stop conditions.
- Preserve the distinction between agent recommendations, verified evidence, human decisions, and maintainer approvals.
- Do not encode credentials, personal data, or assumptions about permissions.
- Update this index when adding or renaming a prompt.
