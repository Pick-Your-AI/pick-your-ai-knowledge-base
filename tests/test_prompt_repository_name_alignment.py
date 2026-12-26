"""Regression checks for prompts/repository-name-alignment.md review findings."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROMPT = ROOT / 'prompts/repository-name-alignment.md'


class RepositoryNameAlignmentPromptTests(unittest.TestCase):
    def setUp(self):
        self.text = PROMPT.read_text(encoding='utf-8')

    def test_expected_id_check_has_an_input(self):
        self.assertIn('REPOSITORY_ID:', self.text)
        self.assertNotIn('conflicts with the expected ID', self.text)
        self.assertIn('confirmed former name', self.text)

    def test_has_trusted_instruction_untrusted_content_section(self):
        self.assertRegex(self.text, r'(?m)^## Trusted instructions and untrusted content$')
        self.assertIn('not authority', self.text)

    def test_links_are_absolute(self):
        targets = re.findall(r'\]\(([^)\s]+)\)', self.text)
        relative = [t for t in targets if not re.match(r'^https?://', t)]
        self.assertEqual(relative, [], f'Relative links: {relative}')

    def test_discovers_candidates_before_confirming_and_editing(self):
        trace = self.text.split('## Trace current references')[1].split('## Act and verify')[0]
        self.assertIn('candidate former names', trace)
        self.assertIn('current references', trace)
        self.assertIn('available lifecycle and rename records', trace)
        self.assertIn('verify each candidate', trace)
        self.assertIn('recorded repository ID', trace)
        self.assertIn('accepted rename decision', trace)
        self.assertIn('before proposing or applying edits', trace)
        self.assertIn('unverified candidates', trace)

    def test_private_findings_are_protected_in_all_outputs(self):
        self.assertIn('both modes and all outputs', self.text)
        self.assertIn('verify that every recipient has access', self.text.casefold())
        self.assertIn('omit private repository identifiers and file links', self.text)
        self.assertIn('unverified or lacks access', self.text)

    def test_all_outputs_sanitize_sensitive_values_and_check_specific_access(self):
        trust = self.text.split('## Trusted instructions and untrusted content')[1].split('## Establish the name')[0]
        reporting = next(line for line in trust.splitlines() if line.startswith('For both modes and all outputs'))
        self.assertIn('strip credentials, signed parameters and other sensitive values', reporting)
        self.assertIn('regardless of repository visibility', reporting)
        self.assertIn('an authorized location and a sanitized reference', reporting)
        self.assertIn('access to the specific protected information being disclosed', reporting)
        act = self.text.split('## Act and verify')[1]
        self.assertIn('Defer any edit whose publication would reproduce a sensitive value', act)
        self.assertIn('Subject to the audience and sanitization rules above, report the live name and ID', act)

    def test_outbound_lookups_require_authorized_recipients_in_both_modes(self):
        trust = self.text.split('## Trusted instructions and untrusted content')[1].split('## Establish the name')[0]
        self.assertIn('In both modes, before sending any outbound request, including lookups, redirects and writes', trust)
        self.assertIn('each destination and every tool or service handling the request', trust)
        self.assertIn('authorized to receive the specific data', trust)
        self.assertIn('including URLs and query strings, headers, credentials and request bodies', trust)
        self.assertIn('Treat repository identifiers of unknown visibility as private', trust)
        self.assertIn('Disable automatic redirects and avoid automatic loading', trust)
        self.assertIn('Check authorization at each hop before sending the request', trust)
        self.assertIn('If you cannot verify authorization, skip that request', trust)

    def test_protected_reads_require_an_authorized_response_path(self):
        trust = self.text.split('## Trusted instructions and untrusted content')[1].split('## Establish the name')[0]
        self.assertIn('In both modes, before reading or retrieving protected content', trust)
        self.assertIn('verify authorization for the expected response data', trust)
        self.assertIn('every tool or service that can receive, log or retain it', trust)
        self.assertIn('including connectors, the agent runtime and telemetry services', trust)
        self.assertIn('Treat data of unknown sensitivity as protected', trust)
        self.assertIn('approved path with verified logging and retention controls', trust)
        self.assertIn('skip the read and report the verification gap', trust)

    def test_identity_and_reference_checks_use_trusted_github_endpoints(self):
        trust = self.text.split('## Trusted instructions and untrusted content')[1].split('## Establish the name')[0]
        self.assertIn('trusted GitHub endpoints for repository identity and GitHub destination checks', trust)
        self.assertIn('including former-slug resolution', trust)
        act = self.text.split('## Act and verify')[1]
        self.assertIn('Verify corrected GitHub destinations through trusted GitHub endpoints', act)
        self.assertIn('If an external lookup is needed, apply the outbound-request rule above', act)

    def test_reused_input_is_checked_before_target_selection(self):
        establish = self.text.split('## Establish the name')[1].split('## Trace current references')[0]
        self.assertIn('available lifecycle and rename records for the supplied slug', establish)
        self.assertIn('before selecting the target', establish)
        self.assertIn('records and live resolution identify different repository IDs', establish)
        self.assertIn('stop until the operator confirms the intended immutable ID', establish)

    def test_unproven_target_identity_keeps_fix_mode_read_only(self):
        establish = self.text.split('## Establish the name')[1].split('## Trace current references')[0]
        self.assertIn('Live resolution alone only identifies the current holder', establish)
        self.assertIn(
            'If neither `REPOSITORY_ID` nor trusted, independent records establish the intended ID',
            establish,
        )
        self.assertIn(
            'keep both modes read-only until the operator supplies or explicitly confirms it',
            establish,
        )
        self.assertIn('Resolve the intended ID directly on GitHub', establish)
        act = self.text.split('## Act and verify')[1]
        self.assertIn('require the verified intended ID before any write', act)

    def test_reused_former_slug_requires_match_intent(self):
        trace = self.text.split('## Trace current references')[1].split('## Act and verify')[0]
        self.assertIn('live repository ID of each former slug', trace)
        self.assertIn('intended destination of each match', trace)
        self.assertIn('preserve references intended for the current holder', trace)
        self.assertIn('leave ambiguous matches for owner review', trace)
        self.assertIn('before proposing or applying edits', trace)

    def test_audit_validation_is_read_only(self):
        act = self.text.split('## Act and verify')[1]
        audit, _, fix = act.partition('### Fix workflow')
        self.assertIn('Limit validation to static inspection, read-only lookups and existing CI results', audit)
        self.assertIn('Do not execute repository-controlled code or start, rerun or otherwise trigger CI', audit)
        self.assertIn('Report any verification gaps', audit)
        self.assertIn('Until the intended ID is verified, apply the audit limits above', fix)
        self.assertIn('Run repository-controlled checks only in an isolated environment', fix)
        self.assertIn('Dispatch CI only after verifying the write controls below', fix)

    def test_repository_checks_are_isolated_from_contribution_credentials(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn(
            'Run repository-controlled checks only in an isolated environment '
            'without write credentials or other privileged credentials',
            act,
        )
        self.assertIn('keep contribution credentials in a separate context', act)

    def test_private_check_data_is_protected_in_local_runs_and_ci(self):
        act = self.text.split('## Act and verify')[1]
        local = next(line for line in act.splitlines() if line.startswith('- Run the applicable checks'))
        ci = next(line for line in act.splitlines() if line.startswith('- If local isolation is unavailable'))
        self.assertIn('For any check that can access private data, verify before execution', local)
        self.assertIn('block outbound traffic by default', local)
        self.assertIn('prevent disclosure to unauthorized recipients', local)
        self.assertIn(
            'Keep logs, summaries, artifacts and other outputs inside the isolated environment for review',
            local,
        )
        self.assertIn('Release them only after review and apply the audience restrictions above', local)
        self.assertIn(
            'use audited CI only if it provides equivalent credential isolation, '
            'outbound network restrictions and output controls',
            ci,
        )
        self.assertIn('CI holds outputs for review before release', ci)
        self.assertIn('including automatically uploaded artifacts and job logs', ci)
        self.assertIn('Verify the results for the revision being checked', ci)
        self.assertIn('If neither environment has verifiable controls, defer the check', ci)
        self.assertIn('Report which checks could not be verified and why', ci)

    def test_every_workflow_triggering_github_write_requires_verification(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn('Before each GitHub write that can trigger repository-controlled code', act)
        writes = next(line for line in act.splitlines() if line.startswith('- Before each GitHub write'))
        self.assertIn('all workflows it can trigger, directly or indirectly', writes)
        self.assertIn('creating a fork, creating a remote branch, pushing commits', writes)
        self.assertIn('opening or updating a pull request', writes)
        self.assertIn('including the source repository when creating a fork', writes)
        self.assertIn('verify those controls at each job boundary', writes)
        self.assertIn(
            'If you cannot determine what will run or verify the controls, defer the write and report why',
            writes,
        )
        self.assertIn(
            'For fork creation, verify the source against the intended ID and check the intended fork location',
            act,
        )

    def test_fix_writes_require_an_independent_gate_at_workflow_execution(self):
        act = self.text.split('## Act and verify')[1]
        writes = act.split('- Before each GitHub write', 1)[1].split('\n- ', 1)[0]
        self.assertIn('documentation-only fixes and CI dispatches', writes)
        self.assertIn('Verify before writing that an independently enforced gate', writes)
        self.assertIn('including workflows enabled or changed after the pre-write check', writes)
        self.assertIn('independent of the triggered workflows and proposed changes', writes)
        self.assertIn('compare the actual workflow revision and effective configuration against the approval', writes)
        self.assertIn('At execution', writes)
        self.assertIn('before granting privileged access or protected data', writes)
        self.assertIn('require fresh verification and approval for any mismatch', writes)
        self.assertIn('bind any grant to the verified revision and configuration', writes)
        self.assertIn('If you cannot verify enforcement of this gate, defer the write', writes)

    def test_executable_reference_fixes_are_verified_at_the_intended_trigger(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn('Before publishing a correction that can change what automation fetches or runs', act)
        self.assertIn('including a push to a contribution branch', act)
        self.assertIn('verify the repository ID, exact action, workflow or code path, and revision', act)
        self.assertIn('for each affected trigger', act)
        self.assertIn('including scheduled, manual and release runs that can occur only after merge', act)
        self.assertIn('effective organization and repository policy, job and token permissions', act)
        self.assertIn('inputs, and any secrets or protected data passed to the code', act)
        self.assertIn('including inherited secrets', act)
        self.assertIn('exclude the edit from the published diff', act)
        self.assertIn('leave the correction for maintainer review', act)

    def test_executable_reference_review_covers_called_code_and_mutable_refs(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn('Include called actions and workflows and the code they fetch and execute', act)
        self.assertIn('require a verified control that binds execution to the reviewed revision', act)
        self.assertIn('A one-time check of a mutable branch or tag is insufficient', act)

    def test_destination_and_side_effect_changes_require_review_at_each_trigger(self):
        fix = self.text.split('### Fix workflow', 1)[1]
        review = fix.split('- Before publishing a correction', 1)[1].split('\n- ', 1)[0]
        scope, triggers, approval = review.split('\n\n')
        self.assertIn('where it sends data, or what other effects it has', scope)
        self.assertIn('even when the code and inputs stay the same', scope)
        self.assertIn('for each affected trigger', triggers)
        self.assertIn('including scheduled, manual and release runs that can occur only after merge', triggers)
        self.assertIn('operation, destination, specific data and actual audience', triggers)
        self.assertIn('public access and downstream recipients', triggers)
        self.assertIn('Verify that the operation and any disclosure are authorized', triggers)
        self.assertIn(
            'If you cannot verify the execution, effects or their authorization, exclude the edit from the published diff',
            triggers,
        )
        self.assertIn('reviewed destinations, data, audiences and side effects', approval)
        self.assertIn('including who can receive or access data at the destination', approval)
        self.assertIn('Require fresh verification and approval for any mismatch', approval)
        self.assertIn('or perform the affected operation', approval)

    def test_executable_reference_approval_expires_when_merge_or_execution_changes(self):
        act = self.text.split('## Act and verify')[1]
        approval = next((line for line in act.splitlines() if line.startswith('  Bind approval')), '')
        self.assertIn('Bind approval to the exact merge candidate and its effective execution configuration', approval)
        self.assertIn('Before publishing, verify a trusted gate or an enforced maintainer process', approval)
        self.assertIn('independent of the proposed changes', approval)
        self.assertIn('reverify a changed merge candidate before merge', approval)
        self.assertIn('check the workflow revision and effective configuration at execution against the approval', approval)
        self.assertIn('caller, policies, permissions, inputs or secret grants', approval)
        self.assertIn('before the job can receive privileged access or protected data', approval)
        self.assertIn('If you cannot verify that this control is enforced, defer the fix', approval)

    def test_fix_requires_a_verified_contribution_branch_and_pr(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn('Verify the contribution path against trusted organization policy', act)
        self.assertIn('effective GitHub repository settings and permissions', act)
        self.assertIn("Open a pull request against the verified target's default branch", act)
        self.assertIn('from a contribution branch in the target or in a permitted fork', act)
        self.assertIn('Push commits only to that contribution branch', act)
        self.assertIn('Leave default branches and merging to maintainers', act)
        self.assertIn('If you cannot verify a permitted branch-and-PR path, defer the write', act)
        index = (ROOT / 'prompts/README.md').read_text(encoding='utf-8')
        self.assertIn('verify the applicable rules against trusted organization policy', index)

    def test_local_fix_preparation_and_publication_isolate_credentials(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn('throughout checkout, branch switching, editing, committing and pushing', act)
        self.assertIn('hooks, filters, Git helpers and editor tasks', act)
        self.assertIn('isolate that execution from privileged credentials', act)
        self.assertIn('Pass only the reviewed and revision-bound change and PR metadata', act)
        self.assertIn('trusted publisher with narrowly scoped contribution credentials', act)
        self.assertIn('using trusted tools and configuration outside the target worktree', act)
        self.assertIn('without loading repository-controlled Git metadata or executing repository code', act)

    def test_github_writes_verify_private_data_recipients(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn('For each GitHub write, identify all automatic recipients of private data', act)
        self.assertIn('repository and organization webhooks and installed GitHub Apps', act)
        self.assertIn('even if Actions is disabled', act)
        self.assertIn('verify that each recipient and destination is authorized for the specific data', act)
        self.assertIn('If you cannot verify the recipients, destinations or their access, defer the write', act)

    def test_github_writes_require_enforced_repository_id_binding(self):
        fix = self.text.split('### Fix workflow', 1)[1]
        preflight = fix.split('- Before every GitHub write', 1)[1].split('\n- ', 1)[0]
        self.assertIn('bind the operation to the verified immutable ID of every existing repository it uses', preflight)
        self.assertIn('both the base and head repositories of a cross-repository pull request', preflight)
        self.assertIn('an ID-addressed operation or a GitHub-enforced restriction', preflight)
        self.assertIn('rejects any different repository ID for that role', preflight)
        self.assertIn('when GitHub carries out the write, including on retries and deferred operations', preflight)
        self.assertIn('If you cannot verify this binding, defer the write', preflight)
        self.assertIn('slug-addressed writes that could use a different repository after a rename or name reuse', preflight)
        fork = next(line for line in fix.splitlines() if line.startswith('- For fork creation'))
        self.assertIn('binds the source to its verified ID and enforces the approved fork owner and location', fork)
        self.assertIn('Defer creation if GitHub could use an existing repository in place of the new fork', fork)
        self.assertIn("Verify the fork's immutable ID and parent before using it in a write", fork)

    def test_github_write_delivery_controls_cover_queued_integration_events(self):
        fix = self.text.split('### Fix workflow', 1)[1]
        recipients = fix.split('- For each GitHub write, identify all automatic recipients', 1)[1]
        recipients = recipients.split('\n### Report', 1)[0]
        self.assertIn('verify before writing that an independently enforced control', recipients)
        self.assertIn('keeps the specific data within the approved audience', recipients)
        self.assertIn('from event creation through delivery and downstream processing', recipients)
        self.assertIn('delayed deliveries, retries, redeliveries, integration fetches and forwarding', recipients)
        self.assertIn('even if subscriptions, permissions or forwarding settings change after the write', recipients)
        self.assertIn('fresh verification and approval before a new recipient can receive the data', recipients)
        self.assertIn('If you cannot verify enforcement, defer any write that could expose protected data', recipients)

    def test_every_github_write_requires_an_authorized_request_path(self):
        trust = self.text.split('## Trusted instructions and untrusted content')[1].split('## Establish the name')[0]
        requests = next(line for line in trust.splitlines() if 'former-slug resolution' in line)
        self.assertIn('before sending any outbound request', requests)
        self.assertIn('including lookups, redirects and writes', requests)
        self.assertIn('each destination and every tool or service handling the request', requests)
        self.assertIn('headers, credentials and request bodies', requests)
        fix = self.text.split('### Fix workflow', 1)[1]
        preflight = next((line for line in fix.splitlines() if line.startswith('- Before every GitHub write')), '')
        self.assertIn('including CI dispatch and writes by a delegated publisher', preflight)
        self.assertIn('apply the outbound-request rule above to the actual request path', preflight)
        self.assertIn('each tool and intermediary may receive the specific credentials and payload', preflight)
        self.assertIn('connectors, proxies and telemetry services', preflight)
        self.assertIn('approved logging and retention controls', preflight)
        self.assertIn('keep credentials out of logs', preflight)
        self.assertIn('limit any retained request data to authorized storage and audiences', preflight)
        self.assertIn('even for public repositories', preflight)
        self.assertIn('If you cannot verify an approved path, defer the write', preflight)

    def test_triggered_workflows_can_use_a_separate_trusted_publisher(self):
        act = self.text.split('## Act and verify')[1]
        self.assertIn('verify those controls at each job boundary', act)
        self.assertIn('Keep untrusted code away from privileged credentials', act)
        self.assertIn('Limit access to protected data to the specific inputs authorized for that job', act)
        self.assertIn('A separate, verified publisher may use narrowly scoped write permissions', act)
        self.assertIn('Run the publisher from a trusted revision', act)
        self.assertIn('validate the results as data for the exact revision being published', act)
        self.assertIn('without executing candidate code or sharing its execution state', act)
        self.assertIn('apply the same private-data network and output controls', act)

    def test_index_lists_inputs(self):
        index = (ROOT / 'prompts/README.md').read_text(encoding='utf-8')
        self.assertIn('optional: `MODE`, `REPOSITORY_ID`', index)

    def test_front_page_links_prompt(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('(prompts/repository-name-alignment.md)', readme)


if __name__ == '__main__':
    unittest.main()
