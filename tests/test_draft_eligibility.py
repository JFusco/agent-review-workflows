"""Local draft eligibility. Disposable checkouts, synthetic findings and receipts only."""
import contextlib
import copy
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_mechanics import MechanicsFixture, fixtures, r


class DraftEligibilityTests(MechanicsFixture, unittest.TestCase):
    def setUp(self):
        config = tempfile.TemporaryDirectory()
        self.addCleanup(config.cleanup)
        environment = patch.dict(os.environ, {'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1',
                                              'XDG_CONFIG_HOME': config.name})
        environment.start()
        self.addCleanup(environment.stop)
        super().setUp()

    def accept(self, data):
        r.accept(self.run, self.state, data,
                 {**r.agent_candidate(self.state, r.role(self.state)), 'observed': {'source': 'fixture'}})

    def complete(self, *, change=True, references=None, extra=False, location=None, commit=True,
                 pending=False, final_rerun=False, companion=None):
        if not self.state['checks']:
            self.use_passing_check()
        findings = [fixtures.finding()]
        if location is not None:
            findings[0]['location'] = location
        if extra:
            findings.extend([{**fixtures.finding(), 'id': 'FIND-002', 'location': 'test_calculator.py'},
                             {**fixtures.finding(), 'id': 'FIND-003'}])
        self.accept(self.response(findings))
        if pending:
            verdict = self.response()
            verdict['findings'][0].update(disposition='PENDING_USER', rationale='Synthetic pending decision.')
            self.accept(verdict)
            self.cli('decide', '--instruction', 'Synthetic decision.')
            self.state = r.read_json(self.run / 'state.json')
        verdict = self.response()
        for item in verdict['findings']:
            item.update(disposition='REJECTED' if item['id'] == 'FIND-003' else 'ACCEPTED',
                        rationale='Private review evidence.')
        self.accept(verdict)
        if change:
            source = self.project / 'calculator.py'
            source.write_text(source.read_text().replace('(len(values) + 1)', 'len(values)') + '\n')
        if companion is not None:
            with companion.open('a') as stream:
                stream.write('\n# Reviewed companion change.\n')
        self.accept(self.repair_response())
        checked = self.response()
        for item in checked['findings']:
            if item['disposition'] == 'ACCEPTED':
                item.update(verification_status='PASSED',
                            verification_evidence=references or ['SOURCE:calculator.py'],
                            rationale='Synthetic reviewer assessment.')
        # The canonical response retains the original definition despite a moved line.
        checked['findings'][0]['location'] = 'calculator.py:123'
        self.accept(checked)
        if final_rerun:
            r.rerun_checks(self.run, self.state)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            r.finish_local(self.run, self.state)
        self.completion_output = output.getvalue()
        self.assertEqual(self.state['status'], 'complete')
        if commit:
            self.head = self.commit_fixture('calculator.py')

    def artifact_path(self, entry):
        return self.run / 'artifacts' / (entry['artifact_id'] + '.json')

    def project_result(self, *, run=None, project=None, head=None, base=None, exit_code=0):
        args = ['review_cli.py', 'draft-eligibility', str(run or self.run), '--project',
                str(project or self.project), '--head', head or self.head, '--pr-base', base or self.state['base']]
        stdout, stderr = io.StringIO(), io.StringIO()
        code = 0
        with patch.object(sys, 'argv', args), patch('sys.stdout', stdout), patch('sys.stderr', stderr):
            try:
                r.main()
            except SystemExit as exc:
                code = exc.code
        self.assertEqual(code, exit_code)
        self.assertEqual(stderr.getvalue(), '')
        value = json.loads(stdout.getvalue())
        self.assertEqual(set(value), {'version', 'eligible', 'findings'})
        self.assertEqual(value['version'], 1)
        self.assertIs(value['eligible'], bool(value['findings']))
        for item in value['findings']:
            self.assertEqual(set(item), {'id', 'evidence'})
            self.assertRegex(item['id'], r'^[0-9a-f]{64}$')
            self.assertIn(item['evidence'], [['source'], ['check'], ['check', 'source']])
        if code:
            self.assertEqual(value['findings'], [])
        return value['findings']

    def test_completion_cue_is_ephemeral_and_contains_no_finding_text(self):
        self.complete()
        self.assertEqual(self.completion_output.count('Private draft candidate'), 1)
        self.assertNotIn('FIND-', self.completion_output)
        self.assertNotIn('Private review evidence', self.completion_output)
        self.assertNotIn('Private draft candidate', json.dumps(r.status_payload(self.run, self.state)))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            r.finish_local(self.run, self.state)
        self.assertEqual(output.getvalue(), '')

    def test_unchanged_repair_does_not_prompt(self):
        self.complete(change=False, commit=False)
        self.assertNotIn('Private draft candidate', self.completion_output)

    def test_only_changed_rechecked_findings_and_no_private_fields(self):
        self.complete(extra=True)
        def inventory():
            return {str(p): p.stat().st_mtime_ns for directory in (self.run, self.project)
                    for p in directory.rglob('*') if p.is_file()}
        before = inventory()
        with patch.object(r, 'evidence_snapshot', side_effect=AssertionError), \
                patch.object(r, 'execute_process', side_effect=AssertionError), \
                patch.object(r, 'github_observation', side_effect=AssertionError), \
                patch.object(r, 'load_runtime_config', side_effect=AssertionError):
            rows = self.project_result()
            self.assertEqual(rows, self.project_result())
        self.assertEqual([x['evidence'] for x in rows], [['source']])
        self.assertEqual(before, inventory())

    def test_check_evidence_requires_exact_receipt_and_permits_same_id_history(self):
        self.complete(references=['CHECK-1-1', 'SOURCE:calculator.py'], location='calculator.py:1')
        current = next((self.run / 'checks').glob('CHECK-1-1-*.json'))
        r.write_new(current.with_name('CHECK-1-1-0.json'), {**self.state['checks'][0], 'output': 'earlier'})
        self.assertEqual(self.project_result()[0]['evidence'], ['check', 'source'])
        current.unlink()
        self.project_result(exit_code=2)

    def test_same_attempt_cannot_have_both_passing_and_failing_receipts(self):
        self.complete(references=['CHECK-1-1'])
        check = self.state['checks'][0]
        folder = self.run / 'checks'
        self.assertEqual(self.project_result()[0]['evidence'], ['check'])
        for stamp in ('0', '9999999999999999999'):
            with self.subTest(stamp=stamp):
                path = folder / f'CHECK-1-1-{stamp}.json'
                r.write_new(path, {**check, 'exit_code': 1})
                self.project_result(exit_code=2)
                path.unlink()
        self.assertEqual(self.project_result()[0]['evidence'], ['check'])

    def test_retained_check_requires_passing_complete_receipt(self):
        self.complete(references=['CHECK-1-1'], final_rerun=True)
        self.assertEqual(self.state['checks'][0]['id'], 'CHECK-1-R1-1')
        retained = self.state['cited_check_receipts']
        old = retained['CHECK-1-1']
        path = next((self.run / 'checks').glob('CHECK-1-1-*.json'))
        self.assertEqual(self.project_result()[0]['evidence'], ['check'])
        for invalid in ({**old, 'exit_code': 1}, {**old, 'id': 'CHECK-1-R2-1'}, {**old, 'output': 42},
                        {key: value for key, value in old.items() if key != 'output'}):
            with self.subTest(receipt=invalid):
                retained['CHECK-1-1'] = invalid
                path.write_text(r.dumps(invalid))
                r.save(self.run, self.state)
                self.project_result(exit_code=2)

    def test_retained_check_rejects_uncited_key_aliasing_cited_id(self):
        self.complete(references=['CHECK-1-1'], final_rerun=True)
        retained = self.state['cited_check_receipts']
        rows = self.project_result()
        self.assertEqual([row['evidence'] for row in rows], [['check']])
        retained['CHECK-1-R1-1'] = copy.deepcopy(retained['CHECK-1-1'])
        r.save(self.run, self.state)
        self.project_result(exit_code=2)
        del retained['CHECK-1-R1-1']
        r.save(self.run, self.state)
        self.assertEqual(self.project_result(), rows)

    def test_no_change_or_unrelated_source_cannot_qualify(self):
        self.complete(change=False)
        self.assertEqual(self.project_result(), [])

    def test_local_clean_filter_is_not_executed_during_inspection(self):
        self.complete()
        marker = self.root / 'executed'
        subprocess.run(['git', '-C', str(self.project), 'config', 'filter.fixture.clean',
                        'touch "' + str(marker) + '"; cat'], check=True)
        (self.project / '.git/info/attributes').write_text('calculator.py filter=fixture\n')
        source = self.project / 'calculator.py'
        source.touch()
        self.assertEqual(len(self.project_result()), 1)
        self.assertFalse(marker.exists())

    def test_staged_textconv_is_not_executed_during_inspection(self):
        self.complete()
        source = self.project / 'calculator.py'
        source.write_text(source.read_text() + '# staged change\n')
        subprocess.run(['git', '-C', str(self.project), 'add', '--', 'calculator.py'], check=True)
        marker = self.root / 'executed'
        subprocess.run(['git', '-C', str(self.project), 'config', 'diff.fixture.textconv',
                        'touch "' + str(marker) + '"; cat'], check=True)
        (self.project / '.git/info/attributes').write_text('calculator.py diff=fixture\n')
        self.project_result(exit_code=2)
        self.assertFalse(marker.exists())

    def test_hidden_worktree_repair_requires_normal_tracked_entry(self):
        self.args.base = self.state['base']
        self.head = self.commit_fixture('calculator.py')
        self.run, self.state = r.initialize(self.args)
        self.complete(commit=False)
        for flag in ('assume-unchanged', 'skip-worktree'):
            with self.subTest(flag=flag):
                subprocess.run(['git', '-C', str(self.project), 'update-index', '--' + flag,
                                'calculator.py'], check=True)
                self.assertEqual(r.verify_target(self.run, self.head, self.state['base'])['status'], 'PASS')
                self.project_result(exit_code=2)
                subprocess.run(['git', '-C', str(self.project), 'update-index', '--no-' + flag,
                                'calculator.py'], check=True)
        self.head = self.commit_fixture('calculator.py')
        self.assertEqual(len(self.project_result()), 1)

    def assert_hidden_companion_requires_commit(self, flag):
        companion = self.project / 'test_calculator.py'
        self.complete(commit=False, companion=companion)
        subprocess.run(['git', '-C', str(self.project), 'update-index', '--' + flag,
                        companion.name], check=True)
        self.head = self.commit_fixture('calculator.py')
        self.assertEqual(r.verify_target(self.run, self.head, self.state['base'])['status'], 'PASS')
        self.project_result(exit_code=2)
        subprocess.run(['git', '-C', str(self.project), 'update-index', '--no-' + flag,
                        companion.name], check=True)
        self.head = self.commit_fixture(companion.name)
        self.assertEqual([row['evidence'] for row in self.project_result()], [['source']])

    def test_assume_unchanged_companion_requires_commit(self):
        self.assert_hidden_companion_requires_commit('assume-unchanged')

    def test_skip_worktree_companion_requires_commit(self):
        self.assert_hidden_companion_requires_commit('skip-worktree')

    def test_ignored_companion_requires_matching_review_inventory(self):
        companion = self.project / 'ignored-companion.py'
        (self.project / '.git/info/exclude').write_text(companion.name + '\n')
        self.args.scope = ['calculator.py', companion.name]
        self.run, self.state = r.initialize(self.args)
        self.complete(companion=companion)
        self.assertEqual(r.verify_target(self.run, self.head, self.state['base'])['status'], 'PASS')
        self.project_result(exit_code=2)
        subprocess.run(['git', '-C', str(self.project), 'add', '-f', '--', companion.name], check=True)
        self.head = self.commit_fixture(companion.name)
        identity = r.verify_target(self.run, self.head, self.state['base'])
        self.assertEqual(identity['conditions']['check_context']['status'], 'BLOCKED')
        self.project_result(exit_code=2)

    def test_absent_scoped_companion_does_not_require_index_entry(self):
        self.args.scope = ['calculator.py', 'absent-companion.py']
        self.run, self.state = r.initialize(self.args)
        self.complete()
        self.assertEqual([row['evidence'] for row in self.project_result()], [['source']])

    def test_global_and_default_excludes_match_review_inventory(self):
        ignore = self.root / 'fixture-ignore'
        ignore.write_text('ignored-local\n')
        config = self.root / 'fixture-gitconfig'
        with patch.dict(os.environ, {'GIT_CONFIG_GLOBAL': str(config)}):
            subprocess.run(['git', 'config', '--global', 'core.excludesFile', str(ignore)], check=True)
            (self.project / 'ignored-local').write_text('Ignored fixture.')
            self.run, self.state = r.initialize(self.args)
            self.complete()
            self.assertEqual(r.verify_target(self.run, self.head, self.state['base'])['status'], 'PASS')
            self.assertEqual(len(self.project_result()), 1)
        default = self.root / 'xdg' / 'git' / 'ignore'
        default.parent.mkdir(parents=True)
        default.write_text(ignore.read_text())
        with patch.dict(os.environ, {'XDG_CONFIG_HOME': str(default.parent.parent)}):
            self.assertEqual(r.verify_target(self.run, self.head, self.state['base'])['status'], 'PASS')
            self.assertEqual(len(self.project_result()), 1)
            (self.project / 'nonignored-local').write_text('Untracked fixture.')
            self.project_result(exit_code=2)

    def test_decision_and_initial_check_recovery_preserve_repair_lineage(self):
        self.use_passing_check()
        r.rerun_checks(self.run, self.state)
        self.complete(pending=True)
        self.assertEqual([e['stage'] for e in self.state['ledger']],
                         ['rerun-checks', 'review', 'adjudicate', 'adjudicate', 'repair', 'recheck', 'finalize'])
        self.assertEqual(len(self.project_result()), 1)
        original = copy.deepcopy(self.state)
        adjudication = self.state['ledger'][3]
        path = self.artifact_path(adjudication)
        artifact = r.read_json(path)
        adjudication['repair_lock']['handoff_revision'] -= 1
        path.write_text(r.dumps({**artifact, **adjudication}))
        r.save(self.run, self.state)
        self.project_result(exit_code=2)
        self.state = original
        path.write_text(r.dumps(artifact))
        review = self.state['ledger'].pop(1)
        pending = self.state['ledger'][1]
        pending['parent_artifact_id'] = review['parent_artifact_id']
        path = self.artifact_path(pending)
        path.write_text(r.dumps({**r.read_json(path), **pending}))
        r.save(self.run, self.state)
        self.project_result(exit_code=2)

    def test_recheck_requires_consistent_canonical_response_and_assessments(self):
        self.complete()
        self.assertEqual(len(self.project_result()), 1)
        entry = next(e for e in self.state['ledger'] if e['stage'] == 'recheck')
        path = self.artifact_path(entry)
        artifact = r.read_json(path)
        self.assertNotEqual(artifact['response']['findings'][0]['location'],
                            artifact['submitted_response']['findings'][0]['location'])
        missing = copy.deepcopy(artifact)
        del missing['response']
        path.write_text(r.dumps(missing))
        self.project_result(exit_code=2)
        for field, value in [('verification_status', 'FAILED'), ('verification_evidence', ['CHECK-1-1'])]:
            with self.subTest(field=field):
                invalid = copy.deepcopy(artifact)
                invalid['response']['findings'][0][field] = value
                path.write_text(r.dumps(invalid))
                self.project_result(exit_code=2)
        invalid = copy.deepcopy(artifact)
        invalid['response']['target_fingerprint'] = '0' * 64
        path.write_text(r.dumps(invalid))
        self.project_result(exit_code=2)
        original_ids = entry['finding_ids']
        entry['finding_ids'] = []
        path.write_text(r.dumps({**artifact, **entry}))
        r.save(self.run, self.state)
        self.project_result(exit_code=2)
        entry['finding_ids'] = original_ids
        entry['finding_assessments'][0]['verification_status'] = 'FAILED'
        path.write_text(r.dumps({**artifact, **entry}))
        r.save(self.run, self.state)
        self.project_result(exit_code=2)

    def test_recheck_requires_selected_frozen_reviewer(self):
        self.state['agent_selections']['opus'] = 1
        self.complete()
        self.assertEqual(len(self.project_result()), 1)
        recheck = next(e for e in self.state['ledger'] if e['stage'] == 'recheck')
        path = self.artifact_path(recheck)
        artifact = r.read_json(path)
        selected = recheck['agent'].copy()
        recheck['agent']['provider'] = 'claude'
        path.write_text(r.dumps({**artifact, **recheck}))
        r.save(self.run, self.state)
        self.project_result(exit_code=2)
        recheck['agent'] = selected
        path.write_text(r.dumps({**artifact, **recheck}))
        self.state['agent_selections']['opus'] = 0
        r.save(self.run, self.state)
        self.project_result(exit_code=2)

    def test_literal_scoped_filename_takes_precedence_over_line_location(self):
        (self.project / 'calculator.py:1').write_text('Literal filename.\n')
        self.args.base = self.commit_fixture('calculator.py:1')
        self.args.scope.append('calculator.py:1')
        self.run, self.state = r.initialize(self.args)
        self.complete(location='calculator.py:1', references=['CHECK-1-1'])
        self.assertEqual(self.project_result(), [])

    def test_input_changed_while_checking_the_head(self):
        self.complete()
        verify = r.verify_target
        def inspect(*args, **kwargs):
            identity = verify(*args, **kwargs)
            r.save(self.run, self.state)
            return identity
        with patch.object(r, 'verify_target', side_effect=inspect):
            self.project_result(exit_code=2)

    def test_receipt_added_while_checking_the_head(self):
        self.complete(references=['CHECK-1-1'])
        check = self.state['checks'][0]
        rows = self.project_result()
        self.assertEqual([row['evidence'] for row in rows], [['check']])
        verify = r.verify_target
        for overrides, exit_code in (
                ({}, 2),
                ({'target_fingerprint': '0' * 64}, 0),
                ({'id': 'CHECK-1-R1-1'}, 0)):
            with self.subTest(overrides=overrides):
                receipt = {**check, 'exit_code': 1, **overrides}
                path = self.run / 'checks' / (receipt['id'] + '-0.json')
                def inspect(*args, **kwargs):
                    identity = verify(*args, **kwargs)
                    r.write_new(path, receipt)
                    return identity
                try:
                    with patch.object(r, 'verify_target', side_effect=inspect):
                        self.assertEqual(self.project_result(exit_code=exit_code), [] if exit_code else rows)
                finally:
                    path.unlink(missing_ok=True)

    def test_source_must_be_for_this_finding(self):
        self.complete(references=['SOURCE:test_calculator.py'])
        self.assertEqual(self.project_result(), [])

    def test_stale_or_substituted_targets_and_invalid_paths_do_not_leak(self):
        self.complete()
        self.project_result(run=self.root / 'private-missing', exit_code=2)
        self.project_result(head='private-input', exit_code=2)
        self.project_result(head='0' * 40, exit_code=2)
        self.project_result(base='0' * 40, exit_code=2)
        sibling = self.root / 'sibling'
        subprocess.run(['git', '-C', str(self.project), 'worktree', 'add', '--quiet', '--detach',
                        str(sibling), self.head], check=True)
        self.project_result(project=sibling, exit_code=2)
        (self.project / 'private-file').write_text('untracked')
        self.project_result(exit_code=2)

    def test_wrong_mode_missing_or_inconsistent_recheck_and_oversized_input(self):
        self.complete()
        for changes in [{'mode': 'diff'}, {'status': 'ready'}, {'schema_version': 2},
                        {'findings': self.state['findings'] * 65}, {'findings': []}]:
            r.save(self.run, {**self.state, **changes})
            self.project_result(exit_code=2)
        r.save(self.run, self.state)
        entry = next(e for e in self.state['ledger'] if e['stage'] == 'recheck')
        path = self.run / 'artifacts' / (entry['artifact_id'] + '.json')
        artifact = r.read_json(path)
        path.write_text(r.dumps({**artifact, 'target_after': 'bad'}))
        self.project_result(exit_code=2)
        path.unlink()
        self.project_result(exit_code=2)
        outside = self.root / 'fixture.json'
        outside.write_text(r.dumps(artifact))
        path.symlink_to(outside)
        self.project_result(exit_code=2)

    def test_unknown_option_and_malformed_json_have_no_private_diagnostic(self):
        self.complete()
        self.project_result(head='--private-option', exit_code=2)
        (self.run / 'state.json').write_text('{"private":true, "private": false}')
        self.project_result(exit_code=2)

    def test_completed_run_without_findings_cannot_qualify(self):
        self.head = self.terminal()
        self.assertEqual(self.project_result(), [])
        final = self.artifact_path(self.state['ledger'][-1])
        artifact = r.read_json(final)
        r.save(self.run, {**self.state, 'checks': []})
        final.write_text(r.dumps({**artifact, 'checks': []}))
        self.project_result(exit_code=2)
        r.save(self.run, self.state)
        final.write_text(r.dumps(artifact))
        next((self.run / 'checks').glob('CHECK-0-1-*.json')).unlink()
        self.project_result(exit_code=2)

    def test_all_rejected_terminal_findings_must_be_resolved_and_well_formed(self):
        self.use_passing_check()
        self.accept(self.response([fixtures.finding()]))
        rejected = self.response()
        rejected['findings'][0].update(disposition='REJECTED', rationale='Synthetic rejection.')
        self.accept(rejected)
        r.finish_local(self.run, self.state)
        self.head = self.commit_fixture('calculator.py')
        self.assertEqual(self.project_result(), [])
        final = self.state['ledger'][-1]
        path = self.artifact_path(final)
        artifact = r.read_json(path)
        original = copy.deepcopy(self.state['findings'][0])
        for changes in ({'disposition': 'OPEN'}, {'severity': 'invalid'}):
            finding = {**original, **changes}
            self.state['findings'] = [finding]
            final['finding_assessments'] = r.finding_assessments([finding])
            response = {**artifact['response'], 'findings': [finding]}
            path.write_text(r.dumps({**artifact, **final, 'findings': [finding], 'response': response}))
            r.save(self.run, self.state)
            self.project_result(exit_code=2)
