"""Deterministic boundaries: temporary Git projects and synthetic provider/GitHub records."""
import copy
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

import test_review_cli as fixtures

r = fixtures.r
PR = 'https://github.com/example/project/pull/12'
ISSUE = 'https://github.com/example/project/issues/8'
OTHER_ISSUE = 'https://github.com/other/repo/issues/3'


class MechanicsFixture:
    response = fixtures.ReviewTests.response
    repair_response = fixtures.ReviewTests.repair_response
    accept = fixtures.ReviewTests.accept
    commit_fixture = fixtures.ReviewTests.commit_fixture
    to_repair = fixtures.ReviewTests.to_repair

    def use_passing_check(self):
        fixtures.ReviewTests.use_passing_check(self)
        r.save(self.run, self.state)

    def setUp(self):
        fixtures.ReviewTests.setUp(self)
        self.state['schema_version'] = 3
        r.save(self.run, self.state)

    def cli(self, action, *extra):
        output = io.StringIO()
        with patch.object(sys, 'argv', ['review_cli.py', action, str(self.run), *extra]), patch('sys.stdout', output):
            try:
                r.main()
            except SystemExit as exc:
                if exc.code != 0:
                    raise
        return output.getvalue()

    def fake_dispatch(self, path='empty'):
        execute = r.execute_process
        def process(argv, cwd, content, call_dir, timeout, require_success=True):
            if call_dir.parent.name != 'calls':
                return execute(argv, cwd, content, call_dir, timeout, require_success)
            r.write_new(call_dir/'invocation.json', {'argv': argv})
            if self.state['stage'] == 'repair':
                source = self.project/'calculator.py'
                source.write_text(source.read_text().replace('(len(values) + 1)', 'len(values)'))
            return 0
        def extract(state, call_dir):
            self.state = state
            data = self.response([] if path == 'empty' else [fixtures.finding()] if state['stage'] == 'review' else None)
            if state['stage'] == 'adjudicate':
                data['findings'][0].update(disposition='REJECTED' if path == 'rejected' else 'ACCEPTED', rationale='Evidence-backed disposition.')
            elif state['stage'] == 'repair':
                data = self.repair_response()
            elif state['stage'] == 'recheck':
                data['findings'][0].update(verification_status='PASSED', verification_evidence=['SOURCE:calculator.py'], rationale='Corrected source satisfies the acceptance check.')
            model, effort = r.agent_settings(state, r.role(state))
            return data, None, {'model': model, 'effort': effort, 'observed': {'source': 'not exposed by CLI output'}}
        return patch.object(r, 'execute_process', side_effect=process), patch.object(r, 'extract_response', side_effect=extract)

    def terminal(self):
        self.use_passing_check()
        self.accept(self.response([]))
        r.finish_local(self.run, self.state)
        return self.commit_fixture('calculator.py')


class MechanicsTests(MechanicsFixture, unittest.TestCase):
    def test_codex_reviewer_dispatch_with_diff_and_claude_writer(self):
        for mode in ('diff', 'implementation'):
            with self.subTest(mode=mode):
                args = copy.deepcopy(self.args)
                args.mode = mode
                args.reviewer_provider = 'codex'
                if mode == 'implementation':
                    args.implementer_model = 'claude-writer'
                self.run, self.state = r.initialize(args)
                self.use_passing_check()
                stages = ['review', 'adjudicate']
                if mode == 'implementation':
                    stages.extend(['repair', 'recheck'])
                execute, extract = self.fake_dispatch('accepted' if mode == 'implementation' else 'rejected')
                auth_stages = []
                with execute, extract, patch.object(r, 'assert_claude_auth', side_effect=lambda state: auth_stages.append(state['stage'])):
                    for stage in stages:
                        self.assertEqual(self.state['stage'], stage)
                        r.advance(self.run, self.state)
                        call = Path(self.state['last_call'])
                        provider = 'claude' if stage == 'repair' else 'codex'
                        self.assertEqual(r.read_json(call / 'agent.json')['provider'], provider)
                        if stage in ('review', 'recheck'):
                            self.assertIn('sandbox_mode="read-only"', r.read_json(call / 'invocation.json')['argv'])
                if mode == 'implementation':
                    r.finish_local(self.run, self.state)
                self.assertEqual(auth_stages, ['repair'] if mode == 'implementation' else [])
                self.assertEqual(self.state['status'], 'complete' if mode == 'implementation' else 'reported')

    def test_new_version_and_exact_matrix(self):
        _, state = r.initialize(copy.deepcopy(self.args))
        self.assertEqual(state['schema_version'], 3)
        self.assertEqual(r.read_json(self.run/'original.json')['schema_version'], 3)
        self.assertEqual(r.packet(state)['schema_version'], 3)
        self.assertEqual(r.status_payload(self.run, state)['schema_version'], 3)
        for mode, version, marker in [('implementation', 2, 'implementation_evidence_version'), ('implementation', 3, 'implementation_response_version'), ('diff', 2, 'implementation_evidence_version'), ('plan', 2, 'plan_protocol_version')]:
            candidate = copy.deepcopy(state)
            candidate.update(mode=mode, schema_version=version)
            candidate[marker] = 2
            r.require_current_protocol(candidate)
        for mode, version in [('plan', 3), ('diff', 3), ('implementation', 1), ('implementation', True), ('implementation', 3.0), ('implementation', '3'), ('implementation', 4)]:
            candidate = copy.deepcopy(state)
            candidate.update(mode=mode, schema_version=version)
            with self.subTest(mode=mode, version=version), self.assertRaises(r.ReviewError):
                r.require_current_protocol(candidate)
        for field in ('implementation_evidence_version', 'implementation_response_version'):
            for value in (None, True, 2.0, '2', 1, 3):
                candidate = copy.deepcopy(state)
                candidate[field] = value
                with self.assertRaises(r.ReviewError):
                    r.require_current_protocol(candidate)

    def test_provider_paths_remove_only_finalizer(self):
        for path, count in [('empty', 1), ('rejected', 2), ('repair', 4)]:
            with self.subTest(path=path):
                self.run, self.state = r.initialize(copy.deepcopy(self.args))
                self.use_passing_check()
                a, b = self.fake_dispatch(path)
                with a, b, patch.object(r, 'assert_claude_auth'):
                    output = self.cli('run')
                self.state = r.read_json(self.run/'state.json')
                self.assertEqual(self.state['status'], 'complete')
                self.assertEqual(len(list((self.run/'calls').glob('*/invocation.json'))), count)
                self.assertEqual(self.state['ledger'][-1]['agent'], {'model': 'local-finalizer', 'effort': 'deterministic'})
                self.assertIn('finalize: local-finalizer (deterministic)', output)
                artifact = r.read_json(self.run/'artifacts'/f'{self.state["ledger"][-1]["artifact_id"]}.json')
                self.assertEqual(artifact['response']['findings'], self.state['findings'])
                self.assertIsNone(artifact['response']['plan_markdown'])
                (self.project/'calculator.py').write_text((fixtures.ROOT/'tests/fixtures/calculator.py').read_text())

    def test_step_local_tail_and_reviewer_only_boundary(self):
        self.use_passing_check()
        a, b = self.fake_dispatch()
        with a, b, patch.object(r, 'assert_claude_auth'):
            self.cli('step', '--reviewer-only')
        state = r.read_json(self.run/'state.json')
        self.assertEqual((state['stage'], state['status']), ('finalize', 'ready'))
        with self.assertRaises(SystemExit) as stopped:
            self.cli('step', '--reviewer-only')
        self.assertEqual(stopped.exception.code, 2)
        with patch.object(r, 'execute_process') as execute, patch.object(r, 'assert_claude_auth') as auth, patch.object(r, 'cli_argv') as argv:
            self.cli('step')
        execute.assert_not_called()
        auth.assert_not_called()
        argv.assert_not_called()
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')

    def test_ordinary_step_completes_clean_reviewer(self):
        self.use_passing_check()
        a, b = self.fake_dispatch()
        with a, b, patch.object(r, 'assert_claude_auth'):
            self.cli('step')
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')

    def test_external_run_does_not_yield_local_tail(self):
        self.use_passing_check()
        a, b = self.fake_dispatch()
        with a, b, patch.object(r, 'assert_claude_auth'):
            self.cli('run', '--external-coordinator')
        self.assertFalse((self.run/'external-request.json').exists())
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')

    def test_external_adjudication_submission_local_tail(self):
        self.use_passing_check()
        self.accept(self.response([fixtures.finding()]))
        r.advance(self.run, self.state, external_coordinator=True)
        data = self.response()
        data['findings'][0].update(disposition='REJECTED', rationale='Observed fixture does not require repair.')
        response_path = self.root/'response.json'
        r.write_new(response_path, data)
        request_bytes = (self.run/'external-request.json').read_bytes()
        with patch.object(r, 'execute_process') as execute:
            self.cli('submit', '--response', str(response_path), '--model', 'gpt-6.3-astra', '--effort', 'xhigh')
        execute.assert_not_called()
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')
        self.assertEqual((self.run/'external-request.json').read_bytes(), request_bytes)

    def test_local_gates_and_check_recovery(self):
        self.state['check_commands'] = [[sys.executable, '-c', 'raise SystemExit(1)']]
        r.perform_checks(self.run, self.state)
        self.accept(self.response([]))
        self.assertEqual(self.state['status'], 'unresolved')
        self.state['check_commands'] = [[sys.executable, '-c', 'pass']]
        # Fixture configuration sets up a transient-failure receipt with the same authorized command.
        r.perform_checks(self.run, self.state)
        self.state['checks'][0]['exit_code'] = 1
        r.save(self.run, self.state)
        r.rerun_checks(self.run, self.state)
        self.assertEqual(self.state['status'], 'complete')
        self.assertEqual([e['stage'] for e in self.state['ledger']], ['review', 'rerun-checks', 'finalize'])
        self.run, self.state = r.initialize(copy.deepcopy(self.args))
        self.use_passing_check()
        self.accept(self.response([]))
        self.state['checks'][0]['exit_code'] = 1
        r.save(self.run, self.state)
        r.finish_local(self.run, self.state)
        self.assertEqual(self.state['status'], 'unresolved')

    def test_local_stale_scope_and_incomplete_findings_reject(self):
        self.use_passing_check()
        self.accept(self.response([]))
        self.state['findings'] = [fixtures.finding()]
        r.finish_local(self.run, self.state)
        self.assertEqual(self.state['status'], 'unresolved')
        self.state.update(status='ready', findings=[])
        (self.project/'test_calculator.py').write_text('unexpected change')
        with self.assertRaises(r.ReviewError):
            r.finish_local(self.run, self.state)
        self.assertEqual(self.state['status'], 'ready')

    def test_local_finalization_rejects_invalid_saved_profiles_without_mutation(self):
        self.use_passing_check()
        self.accept(self.response([]))
        profile = copy.deepcopy(self.state['agent_profile'])
        invalid = [{}, {role: settings for role, settings in profile.items() if role != 'coordinator'}]
        for role, field, value in [('reviewer', 'model', ''), ('coordinator', 'model', 'invalid model'),
                                  ('reviewer', 'effort', 'ultra'), ('implementer', 'effort', None)]:
            candidate = copy.deepcopy(profile)
            candidate[role][field] = value
            invalid.append(candidate)
        for action in ('run', 'step'):
            for candidate in invalid:
                with self.subTest(action=action, profile=candidate):
                    self.state['agent_profile'] = candidate
                    r.save(self.run, self.state)
                    before = r.evidence_snapshot(self.run)
                    with patch.object(r, 'execute_process') as execute, patch.object(r, 'assert_claude_auth') as auth, \
                            patch.object(r, 'cli_argv') as argv, patch.object(r, 'resolve_cli') as resolve, \
                            patch('sys.stderr', io.StringIO()) as errors, self.assertRaises(SystemExit) as stopped:
                        self.cli(action)
                    self.assertEqual(stopped.exception.code, 2)
                    self.assertIn('run agent profile', errors.getvalue())
                    for mock in (execute, auth, argv, resolve):
                        mock.assert_not_called()
                    self.assertEqual(before, r.evidence_snapshot(self.run))
                    saved = r.read_json(self.run/'state.json')
                    self.assertEqual((saved['stage'], saved['status']), ('finalize', 'ready'))
                    self.assertEqual(saved['handoff_revision'], self.state['handoff_revision'])
                    self.assertFalse((self.run/'final.md').exists())
        self.state['agent_profile'] = profile
        r.save(self.run, self.state)
        with patch.object(r, 'execute_process') as execute, patch.object(r, 'assert_claude_auth') as auth:
            self.cli('step')
        execute.assert_not_called()
        auth.assert_not_called()
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')

    def test_completion_save_failure_records_orphan_then_accepts_once(self):
        self.use_passing_check()
        self.accept(self.response([]))
        save = r.save
        def fail(run, state):
            if state['status'] == 'complete':
                raise OSError('injected completion save failure')
            save(run, state)
        with patch.object(r, 'save', side_effect=fail), self.assertRaises(OSError):
            r.finish_local(self.run, self.state)
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'ready')
        r.finish_local(self.run, self.state)
        self.assertEqual(len([e for e in self.state['ledger'] if e['stage'] == 'finalize']), 1)
        self.assertEqual(self.state['ledger'][-1]['orphaned_artifacts'], ['revision-002'])

    def test_completion_render_failure_is_durable_and_historical(self):
        self.use_passing_check()
        self.accept(self.response([]))
        with patch.object(r, 'render', side_effect=KeyboardInterrupt('injected view failure')), self.assertRaises(r.DerivedViewError) as error:
            r.advance(self.run, self.state)
        self.assertIsInstance(error.exception.__cause__, KeyboardInterrupt)
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')
        saved = (self.run/'state.json').read_bytes()
        artifacts = list((self.run/'artifacts').glob('*'))
        shutil.rmtree(self.project)
        with patch.object(r, 'target', side_effect=AssertionError('historical views must not read checkout')), patch.object(r, 'execute_process') as execute:
            self.cli('step')
            self.cli('run')
        execute.assert_not_called()
        self.assertEqual(saved, (self.run/'state.json').read_bytes())
        self.assertEqual(artifacts, list((self.run/'artifacts').glob('*')))
        self.assertIn('Scoped diff', (self.run/'handoff.md').read_text())
        self.assertIn('No findings', (self.run/'final.md').read_text())
        for action in ('retry', 'rerun-checks', 'reconcile', 'decide', 'submit'):
            extra = {'reconcile': ['--note', 'Inspected'], 'decide': ['--instruction', 'Actual decision'],
                     'submit': ['--response', str(self.root/'missing'), '--model', 'gpt-6.3-astra', '--effort', 'xhigh']}.get(action, [])
            with self.subTest(action=action), self.assertRaises(SystemExit):
                self.cli(action, *extra)
        self.assertEqual(saved, (self.run/'state.json').read_bytes())

    def test_completed_v3_verify_target(self):
        head = self.terminal()
        self.assertEqual(r.verify_target(self.run, head, self.state['base'])['status'], 'PASS')

    def test_post_repair_failure_and_retry_do_not_replay_writer(self):
        for failure in ('execution', 'receipt', 'render'):
            with self.subTest(failure=failure):
                (self.project/'calculator.py').write_text((fixtures.ROOT/'tests/fixtures/calculator.py').read_text())
                self.run, self.state = r.initialize(copy.deepcopy(self.args))
                self.use_passing_check()
                self.to_repair()
                a, b = self.fake_dispatch('repair')
                perform, write = r.perform_checks, r.write_new
                def checks(run, state, rerun_attempt=None):
                    if failure == 'execution':
                        raise KeyboardInterrupt('post-repair check interrupted')
                    perform(run, state, rerun_attempt)
                def write_receipt(path, value):
                    if failure == 'receipt' and path.parent.name == 'checks':
                        raise OSError('receipt write failed')
                    write(path, value)
                with a, b, patch.object(r, 'assert_claude_auth'), \
                        patch.object(r, 'perform_checks', side_effect=checks), patch.object(r, 'write_new', side_effect=write_receipt):
                    if failure == 'render':
                        with patch.object(r, 'render', side_effect=OSError('view failed')), self.assertRaises(r.DerivedViewError):
                            r.advance(self.run, self.state)
                    else:
                        with self.assertRaises((OSError, KeyboardInterrupt)):
                            r.advance(self.run, self.state)
                saved = r.read_json(self.run/'state.json')
                self.assertEqual((saved['stage'], saved['status']), ('recheck', 'ready' if failure == 'render' else 'blocked'))
                self.assertEqual(saved['round'], 1)
                self.assertEqual(len([e for e in saved['ledger'] if e['stage'] == 'repair']), 1)
                if failure != 'render':
                    with patch.object(r, 'execute_process') as execute:
                        self.cli('step')
                    execute.assert_not_called()
                    self.cli('retry')
                    saved = r.read_json(self.run/'state.json')
                    self.assertEqual(saved['status'], 'ready')
                self.assertTrue(r.checks_pass(saved))

    def test_version_two_external_finalize_keeps_original_and_profile(self):
        self.state['schema_version'] = 2
        original = r.read_json(self.run/'original.json')
        original.pop('schema_version')
        (self.run/'original.json').write_text(r.dumps(original))
        saved_original = (self.run/'original.json').read_bytes()
        self.use_passing_check()
        self.accept(self.response([]))
        with patch.object(r, 'execute_process') as execute:
            r.advance(self.run, self.state, external_coordinator=True)
        execute.assert_not_called()
        self.assertEqual(self.state['status'], 'awaiting_coordinator')
        data = self.response()
        response = self.root/'external-finalize.json'
        r.write_new(response, data)
        self.cli('submit', '--response', str(response), '--model', 'gpt-6.3-astra', '--effort', 'xhigh')
        self.assertEqual(r.read_json(self.run/'state.json')['ledger'][-1]['agent']['model'], 'gpt-6.3-astra')
        self.assertEqual(saved_original, (self.run/'original.json').read_bytes())

    def test_render_failure_after_provider_keeps_local_tail_ready(self):
        self.use_passing_check()
        a, b = self.fake_dispatch()
        with a, b, patch.object(r, 'assert_claude_auth'), patch.object(r, 'render', side_effect=OSError('derived view')), self.assertRaises(r.DerivedViewError):
            r.advance(self.run, self.state)
        self.assertEqual((self.state['stage'], self.state['status']), ('finalize', 'ready'))
        with patch.object(r, 'execute_process') as execute:
            self.cli('run')
        execute.assert_not_called()
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')

    def test_failing_check_rerun_does_not_leave_ready_finalization(self):
        self.use_passing_check()
        self.accept(self.response([]))
        self.state['check_commands'] = [[sys.executable, '-c', 'raise SystemExit(1)']]
        r.save(self.run, self.state)
        r.rerun_checks(self.run, self.state)
        self.assertEqual(self.state['status'], 'unresolved')
        self.assertEqual(self.state['ledger'][-1]['stage'], 'rerun-checks')

    def check_blocked_recheck(self):
        marker = self.root/'check-ready'
        self.state['check_commands'] = [[sys.executable, '-c',
            f'import pathlib,sys; sys.exit(0 if pathlib.Path({str(marker)!r}).exists() else 1)']]
        self.to_repair()
        r.perform_checks(self.run, self.state)
        r.save(self.run, self.state)
        execute, extract = self.fake_dispatch('repair')
        with execute, extract:
            self.cli('step')
        checked = self.response()
        checked['findings'][0].update(verification_status='BLOCKED',
            verification_evidence=['SOURCE:calculator.py', 'CHECK-1-1'],
            rationale='Source repair is correct; required check failed transiently.')
        self.accept(checked)
        self.assertEqual((self.state['stage'], self.state['status']), ('recheck', 'unresolved'))
        return marker

    def test_check_blocked_recheck_recovers_without_replaying_repair(self):
        marker = self.check_blocked_recheck()
        findings = copy.deepcopy(self.state['findings'])
        frozen = {k: copy.deepcopy(self.state[k]) for k in
                  ('round', 'agent_profile', 'check_commands', 'scope', 'target_fingerprint')}
        receipts = {p: p.read_bytes() for p in (self.run/'checks').rglob('*') if p.is_file()}
        stale = self.response()
        # Another failed rerun must not reopen anything.
        self.cli('rerun-checks')
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'unresolved')
        marker.write_text('ready')
        with patch.object(r, 'execute_process', wraps=r.execute_process) as execute:
            self.cli('rerun-checks')
        self.assertFalse(any('/calls/' in str(c.args[3]) for c in execute.call_args_list))
        self.state = r.read_json(self.run/'state.json')
        self.assertEqual((self.state['stage'], self.state['status']), ('recheck', 'ready'))
        self.assertIsNone(self.state['error'])
        self.assertEqual(self.state['findings'], findings)
        self.assertEqual({k: self.state[k] for k in frozen}, frozen)
        for p, content in receipts.items():
            self.assertEqual(p.read_bytes(), content)
        with self.assertRaises(r.ReviewError):
            r.validate_response(self.state, stale)
        # Repeating recovery while ready does not dispatch or duplicate a repair.
        self.cli('rerun-checks')
        a, b = self.fake_dispatch('repair')
        with a, b, patch.object(r, 'assert_claude_auth'):
            self.cli('run')
        self.state = r.read_json(self.run/'state.json')
        self.assertEqual(self.state['status'], 'complete')
        self.assertEqual(self.state['round'], 1)
        self.assertEqual([e['stage'] for e in self.state['ledger']].count('repair'), 1)
        self.assertEqual(self.state['ledger'][-2]['stage'], 'recheck')

    def test_recheck_retry_uses_current_receipt_over_retained_same_id(self):
        marker = self.check_blocked_recheck()
        marker.touch()
        self.cli('rerun-checks')
        ready = r.read_json(self.run/'state.json')
        self.assertEqual((ready['status'], ready['checks'][0]['id']), ('ready', 'CHECK-1-R1-1'))
        retained = ready['cited_check_receipts']['CHECK-1-1']
        self.assertEqual(r.cited_check(ready, 'CHECK-1-1'), retained)
        with patch.object(r, 'assert_claude_auth'), patch.object(r, 'select_fallback', return_value=False), \
                patch.object(r, 'execute_process', side_effect=r.ProviderCallError('Fixture timeout')), \
                patch('sys.stderr', io.StringIO()), self.assertRaises(SystemExit):
            self.cli('run')
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'blocked')
        self.cli('retry')
        ready = r.read_json(self.run/'state.json')
        current, = ready['checks']
        self.assertEqual((ready['status'], current['id'], current['exit_code']), ('ready', 'CHECK-1-1', 0))
        self.assertEqual(ready['cited_check_receipts']['CHECK-1-1'], retained)
        self.assertEqual(r.cited_check(ready, 'CHECK-1-1'), current)
        self.assertIsNone(r.cited_check(dict(ready, checks=[current, current]), 'CHECK-1-1'))
        self.assertTrue(r.persisted_checks(self.run, ready))
        execute, extract = self.fake_dispatch('repair')
        with execute, extract, patch.object(r, 'assert_claude_auth'):
            self.cli('run')
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')
        self.assertEqual(len(list((self.run/'calls').glob('*-repair'))), 1)
        self.assertEqual(len(list((self.run/'calls').glob('*-recheck'))), 2)

    def test_initial_review_retry_replaces_partial_check_batch_before_dispatch(self):
        first, second = [[sys.executable, '-c', f'print({number})'] for number in (1, 2)]
        self.state['check_commands'] = [first, second]
        r.save(self.run, self.state)
        real_execute = r.execute_process
        _, extract = self.fake_dispatch()
        calls = []

        def dispatch(argv, cwd, content, call_dir, timeout, require_success=True):
            if call_dir.parent.name == 'checks':
                calls.append(argv)
                if calls == [first, second]:
                    raise r.ProviderCallError('Fixture timeout')
                return real_execute(argv, cwd, content, call_dir, timeout, require_success)
            state = r.read_json(self.run/'state.json')
            self.assertEqual(calls, [first, second, first, second])
            self.assertTrue(r.persisted_checks(self.run, state))
            calls.append('review')
            return 0

        with patch.object(r, 'execute_process', side_effect=dispatch), extract, patch.object(r, 'assert_claude_auth'):
            with patch('sys.stderr', io.StringIO()), self.assertRaises(SystemExit):
                self.cli('run')
            blocked = r.read_json(self.run/'state.json')
            self.assertEqual((blocked['status'], [c['id'] for c in blocked['checks']]), ('blocked', ['CHECK-0-1']))
            self.cli('retry')
            with patch('sys.stderr', io.StringIO()) as stderr, self.assertRaises(SystemExit):
                self.cli('step', '--reviewer-only')
            self.assertIn('requires current check receipts', stderr.getvalue())
            self.assertEqual(calls, [first, second])
            self.cli('run')
        self.assertEqual(calls, [first, second, first, second, 'review'])
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'complete')

    def test_failed_checks_pause_before_reviewer_dispatch(self):
        marker = self.root/'check-ready'
        self.state['check_commands'] = [[sys.executable, '-c',
            f'import pathlib,sys; sys.exit(0 if pathlib.Path({str(marker)!r}).exists() else 1)']]
        self.to_repair()
        source = self.project/'calculator.py'
        source.write_text(source.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(self.repair_response())
        with patch.object(r, 'execute_process') as execute, patch.object(r, 'assert_claude_auth') as auth:
            self.cli('run')
        execute.assert_not_called()
        auth.assert_not_called()
        self.state = r.read_json(self.run/'state.json')
        self.assertEqual((self.state['stage'], self.state['status']), ('recheck', 'blocked'))
        self.cli('rerun-checks')
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'blocked')
        marker.write_text('ready')
        self.cli('rerun-checks')
        self.state = r.read_json(self.run/'state.json')
        self.assertEqual((self.state['stage'], self.state['status']), ('recheck', 'ready'))
        a, b = self.fake_dispatch('repair')
        with a, b, patch.object(r, 'assert_claude_auth'):
            self.cli('run')
        self.state = r.read_json(self.run/'state.json')
        self.assertEqual(self.state['status'], 'complete')
        self.assertEqual([e['stage'] for e in self.state['ledger']].count('recheck'), 1)
        self.assertEqual(self.state['round'], 1)

    def test_ordinary_retry_can_replace_failed_receipt_without_replaying_writer(self):
        marker = self.root/'post-repair'
        self.state['check_commands'] = [[sys.executable, '-c',
                                         f'from pathlib import Path; assert Path({str(marker)!r}).exists()']]
        r.perform_checks(self.run, self.state)
        self.to_repair()
        (self.project/'calculator.py').write_text('def average(values): return sum(values)/len(values)\n')
        self.accept(self.repair_response())
        r.advance(self.run, self.state)
        self.assertEqual(self.state['status'], 'blocked')
        marker.touch()
        self.cli('retry')
        self.state = r.read_json(self.run/'state.json')
        self.assertTrue(r.checks_pass(self.state))
        self.assertEqual(len(list((self.run/'checks').glob('CHECK-1-1-*.json'))), 2)
        data = self.response()
        data['findings'][0].update(verification_status='PASSED', verification_evidence=['SOURCE:calculator.py'],
                                   rationale='The source now divides by the count.')
        self.accept(data)
        r.finish_local(self.run, self.state)
        self.assertEqual(self.state['status'], 'complete')
        receipts = r.snapshot_records(r.evidence_snapshot(self.run), 'checks/')
        self.assertEqual(r.local_check_condition(self.state, receipts)['status'], 'PASS')
        self.assertEqual([entry['stage'] for entry in self.state['ledger']].count('repair'), 1)

    def test_check_recovery_does_not_reopen_substantive_or_unrelated_gaps(self):
        marker = self.check_blocked_recheck()
        baseline = copy.deepcopy(self.state)
        marker.write_text('ready')
        for gap in ('FAILED', 'UNVERIFIED', 'OPEN', 'PENDING_USER', 'legacy', 'passing', 'missing', 'stale'):
            with self.subTest(gap=gap):
                self.state = copy.deepcopy(baseline)
                if gap in ('FAILED', 'UNVERIFIED'):
                    self.state['findings'][0]['verification_status'] = gap
                elif gap in ('OPEN', 'PENDING_USER'):
                    extra = fixtures.finding()
                    extra.update(id='FIND-002', disposition=gap)
                    self.state['findings'].append(extra)
                elif gap == 'legacy':
                    self.state['schema_version'] = 2
                elif gap == 'passing':
                    self.state['checks'][0]['exit_code'] = 0
                elif gap == 'missing':
                    self.state['checks'] = []
                else:
                    self.state['checks'][0]['target_fingerprint'] = '0'*64
                findings = copy.deepcopy(self.state['findings'])
                r.rerun_checks(self.run, self.state)
                self.assertEqual(self.state['status'], 'unresolved')
                self.assertEqual(self.state['findings'], findings)


class CollectionTests(MechanicsFixture, unittest.TestCase):
    # Reuse setup and fixture utilities without rerunning the completion suite.
    def pr_record(self, **overrides):
        return {'url': PR, 'title': 'Reviewed change', 'body': 'Acceptance criteria', 'state': 'OPEN', 'isDraft': False,
                'headRefOid': self.head, 'baseRefOid': self.state['base'], 'updatedAt': '2026-10-04T10:00:00Z',
                'closingIssuesReferences': [{'url': ISSUE}], 'mergeable': 'MERGEABLE', 'reviewDecision': 'APPROVED', **overrides}

    def hosted(self, pr=None, checks=None, code=0, second_pr=None, second_checks=None, mutate=None, second_code=None):
        counts = {'pr': 0, 'checks': 0}
        real_command = r.command
        def command(argv, cwd, timeout=30):
            if argv[0] == 'git':
                return real_command(argv, cwd, timeout)
            self.assertEqual(argv[0], 'gh')
            if argv[1:3] == ['pr', 'view']:
                counts['pr'] += 1
                value = second_pr if counts['pr'] == 2 and second_pr is not None else pr or self.pr_record()
                if counts['pr'] == 2 and mutate:
                    mutate()
                return subprocess.CompletedProcess(argv, 0, json.dumps(value), '')
            if argv[1:3] == ['issue', 'view']:
                return subprocess.CompletedProcess(argv, 0, json.dumps({'url': argv[3], 'title': 'Expected change', 'body': 'Requirement', 'state': 'OPEN'}), '')
            self.assertEqual(argv[1:3], ['pr', 'checks'])
            counts['checks'] += 1
            value = second_checks if counts['checks'] == 2 and second_checks is not None else checks if checks is not None else [
                {'name': 'test', 'state': 'SUCCESS', 'bucket': 'pass', 'link': 'https://example.invalid/check/1'}]
            check_code = second_code if counts['checks'] == 2 and second_code is not None else code
            return subprocess.CompletedProcess(argv, check_code, json.dumps(value), '')
        return patch.object(r, 'command', side_effect=command)

    def setUp(self):
        super().setUp()
        self.head = self.terminal()

    def test_delivery_pass_readonly_and_multiple_issue_urls(self):
        pr = self.pr_record(closingIssuesReferences=[{'url': ISSUE}, {'url': OTHER_ISSUE}])
        before = r.evidence_snapshot(self.run)
        project_before = r.inventory(self.project)
        with self.hosted(pr=pr) as gh, patch.object(r, 'execute_process') as execute, patch.object(r, 'resolve_cli') as resolve, patch.object(r, 'render') as render, patch.object(r, 'project_lock') as lock:
            output = self.cli('delivery-evidence', '--pr', PR)
        report = json.loads(output)
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(report['evidence']['semantic_coverage'], 'not_assessed')
        self.assertEqual(report['conditions']['identity']['report']['conditions']['eligible_run']['status'], 'PASS')
        self.assertEqual(len([c for c in gh.call_args_list if c.args[0][0] == 'gh']), 8)
        for mock in (execute, resolve, render, lock):
            mock.assert_not_called()
        self.assertEqual(before, r.evidence_snapshot(self.run))
        self.assertEqual(project_before, r.inventory(self.project))

    def test_hosted_conditions_matrix(self):
        for field, value, expected in [('state', 'CLOSED', 'BLOCKED'), ('state', 'MERGED', 'BLOCKED'),
                ('isDraft', True, 'BLOCKED'), ('isDraft', None, 'UNKNOWN'), ('mergeable', 'CONFLICTING', 'BLOCKED'),
                ('mergeable', 'UNKNOWN', 'UNKNOWN'), ('mergeable', '', 'UNKNOWN'),
                ('reviewDecision', 'REVIEW_REQUIRED', 'BLOCKED'), ('reviewDecision', 'CHANGES_REQUESTED', 'BLOCKED'),
                ('reviewDecision', '', 'UNKNOWN'), ('closingIssuesReferences', [], 'UNKNOWN'),
                ('closingIssuesReferences', [{'number': 8}], 'UNKNOWN'),
                ('headRefOid', None, 'UNKNOWN'), ('body', None, 'UNKNOWN'), ('url', 'https://github.com/example/project/pull/99', 'BLOCKED')]:
            with self.subTest(field=field, value=value), self.hosted(pr=self.pr_record(**{field: value})):
                self.assertEqual(r.delivery_evidence(self.run, PR)['status'], expected)

    def test_required_check_state_exit_matrix(self):
        for state, bucket, code, expected in [('SUCCESS', 'pass', 0, 'PASS'), ('SUCCESS', 'pass', 1, 'UNKNOWN'),
            ('FAILURE', 'fail', 1, 'BLOCKED'), ('PENDING', 'pending', 8, 'BLOCKED'),
            ('CANCELLED', 'cancel', 1, 'BLOCKED'), ('SKIPPED', 'skipping', 0, 'UNKNOWN'),
            ('NEUTRAL', 'pass', 0, 'UNKNOWN'), ('FAILURE', 'pass', 0, 'BLOCKED'), ('SUCCESS', 'pending', 8, 'BLOCKED')]:
            with self.subTest(state=state, bucket=bucket), self.hosted(checks=[{'name': 'test', 'state': state, 'bucket': bucket, 'link': ''}], code=code):
                self.assertEqual(r.delivery_evidence(self.run, PR)['status'], expected)
        for rows in ([], [{}], [{'name': 'test', 'bucket': 'pass'}], [{'name': 'test', 'bucket': 'pass', 'state': 'SUCCESS', 'link': None}]):
            with self.hosted(checks=rows):
                self.assertEqual(r.delivery_evidence(self.run, PR)['conditions']['required_checks']['status'], 'UNKNOWN')

    def test_changed_hosted_or_local_overrides_blocker(self):
        for local in (False, True):
            with self.subTest(local=local), self.hosted(pr=self.pr_record(isDraft=True),
                 second_pr=None if local else self.pr_record(isDraft=True, updatedAt='changed'),
                 mutate=(lambda: (self.run/'calls'/'new').mkdir()) if local else None):
                report = r.delivery_evidence(self.run, PR)
            self.assertEqual(report['status'], 'UNKNOWN')
            self.assertEqual(report['conditions']['pr_state']['status'], 'BLOCKED')
        with self.hosted(second_checks=[{'name': 'test', 'state': 'PENDING', 'bucket': 'pending', 'link': ''}]):
            self.assertEqual(r.delivery_evidence(self.run, PR)['status'], 'UNKNOWN')

    def test_checkout_changes_override_identity_blockers(self):
        real_run, verify = subprocess.run, r.verify_target
        for change, expected, code in [('head', 'UNKNOWN', 2), ('status', 'UNKNOWN', 2), ('stable-mismatch', 'BLOCKED', 1)]:
            reads, nested = {'head': 0, 'status': 0}, []
            def checkout(argv, *args, **kwargs):
                result = real_run(argv, *args, **kwargs)
                if argv == ['git', 'rev-parse', '--verify', 'HEAD^{commit}']:
                    reads['head'] += 1
                    if change == 'stable-mismatch' or (change == 'head' and reads['head'] == 2):
                        result.stdout = (self.state['base'] + '\n').encode()
                elif argv == ['git', '--no-optional-locks', 'status', '--porcelain=v1', '-z', '--untracked-files=all']:
                    reads['status'] += 1
                    if change == 'status' and reads['status'] == 2:
                        result.stdout = b' M calculator.py\0'
                return result
            def identity(*args):
                report = verify(*args)
                nested.append(copy.deepcopy(report))
                return report
            with self.subTest(change=change), self.hosted(), patch.object(subprocess, 'run', side_effect=checkout), \
                    patch.object(r, 'verify_target', side_effect=identity), \
                    patch.object(sys, 'argv', ['review_cli.py', 'delivery-evidence', str(self.run), '--pr', PR]), \
                    patch('sys.stdout', io.StringIO()) as output, self.assertRaises(SystemExit) as stopped:
                r.main()
            report = json.loads(output.getvalue())
            self.assertEqual(stopped.exception.code, code)
            self.assertEqual(report['status'], expected)
            self.assertEqual(report['conditions']['identity']['report'], nested[0])
            self.assertEqual(report['conditions']['identity']['status'], 'BLOCKED')
            stable = report['conditions']['stable_observation']
            self.assertEqual(stable['status'], 'PASS' if change == 'stable-mismatch' else 'UNKNOWN')
            self.assertEqual(stable['changed_checkout'], change != 'stable-mismatch')
            self.assertEqual(nested[0]['conditions']['stable_checkout']['status'],
                             'PASS' if change == 'stable-mismatch' else 'BLOCKED')

    def test_required_check_reread_exit_and_usable_blockers(self):
        for first_state, second_state, first_code, second_code, expected, exit_code in [
                ('SUCCESS', 'SUCCESS', 0, 1, 'UNKNOWN', 2),
                ('SUCCESS', 'SUCCESS', 0, 0, 'PASS', 0),
                ('PENDING', 'PENDING', 8, 8, 'BLOCKED', 1),
                ('SUCCESS', 'PENDING', 0, 8, 'UNKNOWN', 2)]:
            first_rows = [{'name': 'test', 'state': first_state,
                           'bucket': 'pass' if first_state == 'SUCCESS' else 'pending', 'link': ''}]
            second_rows = [{'name': 'test', 'state': second_state,
                            'bucket': 'pass' if second_state == 'SUCCESS' else 'pending', 'link': ''}]
            with self.subTest(first=first_state, second=second_state, second_code=second_code), \
                    self.hosted(checks=first_rows, code=first_code, second_checks=second_rows, second_code=second_code), \
                    patch.object(sys, 'argv', ['review_cli.py', 'delivery-evidence', str(self.run), '--pr', PR]), \
                    patch('sys.stdout', io.StringIO()) as output, self.assertRaises(SystemExit) as stopped:
                r.main()
            report = json.loads(output.getvalue())
            self.assertEqual(stopped.exception.code, exit_code)
            self.assertEqual(report['status'], expected)
            observations = report['evidence']['hosted']['required_checks']
            self.assertEqual([item['exit_code'] for item in observations], [first_code, second_code])
            stable = report['conditions']['stable_observation']
            self.assertEqual(stable['status'], 'UNKNOWN' if expected == 'UNKNOWN' else 'PASS')
            if second_state == 'SUCCESS' and second_code:
                self.assertIn(observations[1]['argv'], stable['unavailable_rereads'])

    def test_missing_network_malformed_and_identity_blocker(self):
        with patch.object(r, 'command', side_effect=r.ReviewError('gh unavailable')):
            self.assertEqual(r.delivery_evidence(self.run, PR)['status'], 'UNKNOWN')
        with patch.object(r, 'command', return_value=subprocess.CompletedProcess([], 1, 'not JSON', 'access unavailable')):
            self.assertEqual(r.delivery_evidence(self.run, PR)['status'], 'UNKNOWN')
        (self.project/'test_calculator.py').write_text('changed context')
        with self.hosted(pr=self.pr_record(reviewDecision='')):
            report = r.delivery_evidence(self.run, PR)
        self.assertEqual(report['status'], 'BLOCKED')
        self.assertEqual(report['conditions']['identity']['status'], 'BLOCKED')

    def test_terminal_evidence_precedes_empty_and_rejected_shortcuts(self):
        records = r.snapshot_records(r.evidence_snapshot(self.run), 'artifacts/')
        self.assertEqual(r.finding_condition(self.state, records, [])['status'], 'PASS')
        self.assertEqual(r.finding_condition(self.state, [], [])['status'], 'UNKNOWN')
        terminal = next(row['value'] for row in records if row['value']['stage'] == 'finalize')
        rejected = dict(fixtures.finding(), disposition='REJECTED', rationale='Counterexample disproved.')
        terminal['findings'] = [rejected]
        self.state['findings'] = [rejected]
        self.assertEqual(r.finding_condition(self.state, records, [])['status'], 'PASS')
        terminal['findings'] = [dict(rejected, disposition='ACCEPTED')]
        for hidden in ([], [rejected]):
            self.state['findings'] = hidden
            self.assertEqual(r.finding_condition(self.state, records, [])['status'], 'BLOCKED')
        terminal['findings'] = [None]
        self.assertEqual(r.finding_condition(self.state, records, [])['status'], 'UNKNOWN')

    def test_finding_condition_requires_agreeing_terminal_stages(self):
        for mode in ('implementation', 'diff'):
            with self.subTest(mode=mode):
                if mode == 'diff':
                    self.args.base = self.state['base']
                    fixtures.ReviewTests.start_diff(self)
                    self.use_passing_check()
                    self.accept(self.response([]))
                    self.accept(self.response([]))
                self.assertEqual(self.state['status'], 'complete' if mode == 'implementation' else 'reported')
                records = r.snapshot_records(r.evidence_snapshot(self.run), 'artifacts/')
                self.assertEqual(r.finding_condition(self.state, records, [])['status'], 'PASS')
                wrong_stage = dict(self.state, stage='review')
                self.assertEqual(r.finding_condition(wrong_stage, records, [])['status'], 'BLOCKED')
                ledger = copy.deepcopy(self.state['ledger'])
                missing_stage = dict(self.state, ledger=ledger)
                ledger[-1].pop('stage')
                self.assertEqual(r.finding_condition(missing_stage, records, [])['status'], 'UNKNOWN')
                ledger[-1]['stage'] = False
                self.assertEqual(r.finding_condition(missing_stage, records, [])['status'], 'UNKNOWN')

    def test_strict_receipts_match_on_disk_before_dispatch_or_completion(self):
        current = self.state['checks'][0]
        path = next((self.run/'checks').glob('*.json'))
        for field, value in [('exit_code', False), ('exit_code', 0.0), ('exit_code', '0'), ('argv', ['other']),
                             ('id', 'CHECK-0-R8-1'), ('target_fingerprint', 'old'), ('output', None)]:
            with self.subTest(field=field, value=value):
                check = {**current, field: value}
                state = dict(self.state, checks=[check])
                self.assertFalse(r.checks_pass(state))
                self.assertFalse(r.persisted_checks(self.run, state))
                self.assertNotEqual(r.local_check_condition(state, [{'value': check}])['status'], 'PASS')
                path.write_text(r.dumps(check))
                self.assertFalse(r.persisted_checks(self.run, self.state))
                self.assertNotEqual(r.local_check_condition(self.state, [{'value': check}])['status'], 'PASS')
                path.write_text(r.dumps(current))
        path.unlink()
        self.assertFalse(r.persisted_checks(self.run, self.state))
        state = dict(self.state, status='ready', stage='adjudicate')
        with patch.object(r, 'execute_process') as execute, self.assertRaises(r.ReviewError):
            r.advance(self.run, state)
        execute.assert_not_called()

    def test_local_checks_and_verification_conditions(self):
        receipts = [x for x in r.snapshot_records(r.evidence_snapshot(self.run), 'checks/') if '/' not in x['source'][7:]]
        self.assertEqual(r.local_check_condition(self.state, receipts)['status'], 'PASS')
        self.assertEqual(r.local_check_condition(self.state, [])['status'], 'UNKNOWN')
        self.state['checks'][0]['target_fingerprint'] = 'stale'
        self.assertEqual(r.local_check_condition(self.state, receipts)['status'], 'BLOCKED')
        self.state['findings'] = [fixtures.finding()]
        self.assertEqual(r.finding_condition(self.state, [], [])['status'], 'UNKNOWN')
        self.state['findings'][0].update(disposition='ACCEPTED', verification_status='PASSED', verification_evidence=['SOURCE:calculator.py'])
        self.assertEqual(r.finding_condition(self.state, [], [])['status'], 'UNKNOWN')
        self.state['findings'][0].update(disposition='REJECTED')
        self.assertEqual(r.finding_condition(self.state, [], [])['status'], 'UNKNOWN')

    def test_local_checks_accept_matching_receipt_among_same_id_history(self):
        current = copy.deepcopy(self.state['checks'][0])
        old = {**current, 'output': 'Earlier execution with different timing output.'}
        old_path = self.run/'checks'/'earlier-attempt.json'
        r.write_new(old_path, old)
        def receipts():
            return [record for record in r.snapshot_records(r.evidence_snapshot(self.run), 'checks/')
                    if '/' not in record['source'][7:]]
        self.assertEqual(r.local_check_condition(self.state, receipts())['status'], 'PASS')
        for path in (self.run/'checks').glob('*.json'):
            if r.read_json(path) == current:
                path.unlink()
        self.assertEqual(r.local_check_condition(self.state, receipts())['status'], 'BLOCKED')
        old_path.unlink()
        self.assertEqual(r.local_check_condition(self.state, receipts())['status'], 'UNKNOWN')

    def test_local_checks_block_contradictory_ids_without_disk_proof(self):
        receipt = self.state['checks'][0]
        argv = receipt['argv']
        checks = [dict(receipt, id=f'CHECK-1-R2-{i}') for i in (1, 2)]
        state = dict(self.state, round=1, check_rerun_count=2, check_commands=[argv, argv], checks=checks)
        self.assertEqual(r.local_check_condition(state, [{'value': c} for c in checks])['status'], 'PASS')
        self.assertEqual(r.local_check_condition(state, [])['status'], 'UNKNOWN')
        for check_id in ('CHECK-0-R2-1', 'CHECK-1-R2-2', 'CHECK-1-R1-1', 'CHECK-1-1'):
            with self.subTest(check_id=check_id):
                stale = dict(state, checks=[dict(checks[0], id=check_id), checks[1]])
                self.assertEqual(r.local_check_condition(stale, [])['status'], 'BLOCKED')


    def test_independent_recheck_support_and_stale_references(self):
        (self.project/'calculator.py').write_text((fixtures.ROOT/'tests/fixtures/calculator.py').read_text())
        self.args.base = self.state['base']
        self.run, self.state = r.initialize(copy.deepcopy(self.args))
        self.use_passing_check()
        a, b = self.fake_dispatch('repair')
        with a, b, patch.object(r, 'assert_claude_auth'):
            self.cli('run')
        self.state = r.read_json(self.run/'state.json')
        snapshot = r.evidence_snapshot(self.run)
        artifacts = r.snapshot_records(snapshot, 'artifacts/')
        receipts = [x for x in r.snapshot_records(snapshot, 'checks/') if '/' not in x['source'][7:]]
        self.assertEqual(r.finding_condition(self.state, artifacts, receipts)['status'], 'PASS')
        self.assertEqual(r.finding_condition(self.state, [], receipts)['status'], 'UNKNOWN')
        fallback, fallback_artifacts = copy.deepcopy(self.state), copy.deepcopy(artifacts)
        candidate = fallback['agent_fallbacks']['reviewer'][0]
        agent = {'model': candidate['model'], 'effort': candidate['effort'], 'observed': {'source': 'fixture'}}
        recheck = next(entry for entry in fallback['ledger'] if entry['stage'] == 'recheck')
        recheck['agent'] = agent
        next(x for x in fallback_artifacts if x['source'] == f'artifacts/{recheck["artifact_id"]}.json')['value']['agent'] = agent
        self.assertEqual(r.finding_condition(fallback, fallback_artifacts, receipts)['status'], 'PASS')
        fallback['agent_fallbacks']['reviewer'] = []
        self.assertEqual(r.finding_condition(fallback, fallback_artifacts, receipts)['status'], 'BLOCKED')
        malformed = copy.deepcopy(self.state)
        malformed['findings'][0].pop('id')
        self.assertEqual(r.finding_condition(malformed, artifacts, receipts)['status'], 'UNKNOWN')
        stale = copy.deepcopy(self.state)
        stale['findings'][0]['verification_evidence'] = ['SOURCE:missing.py']
        self.assertEqual(r.finding_condition(stale, artifacts, receipts)['status'], 'BLOCKED')
        stale['findings'][0]['verification_evidence'] = ['CHECK-old']
        stale['cited_check_receipts'] = {'CHECK-old': {'id': 'CHECK-old', 'target_fingerprint': 'old'}}
        self.assertEqual(r.finding_condition(stale, artifacts, receipts + [{'source': 'checks/old.json', 'value': stale['cited_check_receipts']['CHECK-old']}])['status'], 'BLOCKED')

    def test_hosted_order_and_issue_rereads(self):
        real = r.command
        pr = self.pr_record(closingIssuesReferences=[{'url': ISSUE}, {'url': OTHER_ISSUE}])
        second = self.pr_record(closingIssuesReferences=[{'url': OTHER_ISSUE}, {'url': ISSUE}])
        with self.hosted(pr=pr, second_pr=second):
            self.assertEqual(r.delivery_evidence(self.run, PR)['status'], 'PASS')
        for failure in ('unavailable', 'changed', 'malformed'):
            seen = {}
            with self.hosted(pr=pr):
                hosted_command = r.command
                def issues(argv, cwd, timeout=30):
                    if argv[0] == 'git':
                        return real(argv, cwd, timeout)
                    if argv[1:3] == ['issue', 'view']:
                        seen[argv[3]] = seen.get(argv[3], 0) + 1
                        if failure == 'unavailable':
                            raise r.ReviewError('Issue inaccessible')
                        if failure == 'malformed':
                            return subprocess.CompletedProcess(argv, 0, '{}', '')
                        if seen[argv[3]] == 2:
                            return subprocess.CompletedProcess(argv, 0, json.dumps({'url': argv[3], 'title': 'changed', 'body': 'Requirement', 'state': 'OPEN'}), '')
                    return hosted_command(argv, cwd, timeout)
                with patch.object(r, 'command', side_effect=issues):
                    self.assertEqual(r.delivery_evidence(self.run, PR)['status'], 'UNKNOWN')

    def comparison(self):
        candidate = self.root/'candidate'
        shutil.copytree(self.run, candidate)
        return candidate

    def test_comparison_historical_exact_inputs_and_context(self):
        candidate = self.comparison()
        state = r.read_json(candidate/'state.json')
        state.update(schema_version=1, agent_profile=None)
        r.save(candidate, state)
        before = r.evidence_snapshot(self.run), r.evidence_snapshot(candidate)
        with patch.object(r, 'command') as command, patch.object(r, 'execute_process') as execute, patch.object(r, 'project_lock') as lock, patch.object(r, 'render') as render:
            report = r.compare_runs(self.run, candidate)
        self.assertEqual(report['status'], 'COMPARABLE')
        self.assertIn('protocol', report['comparability']['context_differences'])
        for mock in (command, execute, lock, render):
            mock.assert_not_called()
        self.assertEqual(before, (r.evidence_snapshot(self.run), r.evidence_snapshot(candidate)))
        original = r.read_json(candidate/'original.json')
        original['requirements'] += '\n'
        (candidate/'original.json').write_text(r.dumps(original))
        self.assertEqual(r.compare_runs(self.run, candidate)['status'], 'NOT_COMPARABLE')
        (candidate/'original.json').unlink()
        self.assertEqual(r.compare_runs(self.run, candidate)['status'], 'UNKNOWN')

    def test_comparison_reports_recovery_context_without_changing_comparability(self):
        candidate = self.comparison()
        state = r.read_json(candidate/'state.json')
        state['agent_selections'] = {'opus': 1}
        state['fallback_history'] = [{'stage': 'review', 'reason': 'fixture capacity failure'}]
        state['timeout_history'] = [{'stage': 'review', 'from': 60, 'to': 7200}]
        state['timeout'] = 7200
        r.save(candidate, state)
        report = r.compare_runs(self.run, candidate)
        self.assertEqual(report['status'], 'COMPARABLE')
        self.assertEqual(sorted(report['comparability']['context_differences']),
                         ['agent_selections', 'fallback_history', 'timeout', 'timeout_history'])
        self.assertEqual(report['comparability']['context_differences']['agent_selections'],
                         {'baseline': self.state.get('agent_selections', {}), 'candidate': {'opus': 1}})
        historical = self.root/'historical'
        shutil.copytree(self.run, historical)
        old = r.read_json(historical/'state.json')
        for key in r.RECOVERY_CONTEXT:
            old.pop(key, None)
        r.save(historical, old)
        evidence = r.compare_runs(historical, historical)['baseline']
        self.assertEqual({k: evidence[k] for k in r.RECOVERY_CONTEXT},
                         {'agent_fallbacks': {}, 'agent_selections': {}, 'fallback_history': [],
                          'response_corrections': [], 'response_rejections': [],
                          'timeout_history': [], 'timeout': None})

    def test_attempts_acceptance_provenance_and_individual_usage(self):
        agents = [{'model': 'claude-opus-5-5', 'effort': 'high', 'observed': {'source': 'Claude modelUsage', 'model': 'different'}},
                  {'model': 'gpt-6.3-astra', 'effort': 'max', 'observed': {'source': 'not exposed by CLI output', 'model': None}},
                  {'model': 'gpt-6.3-astra', 'effort': 'max', 'observed': {'source': 'caller attestation; not provider-verified'}},
                  {'model': 'local-finalizer'}, {'model': 'local-checks'}, {'model': 'operator'},
                  {'model': 'fixture', 'observed': {'source': 'fixture'}}, {'model': 'unknown'}]
        self.state['ledger'] = [{'stage': 'same-stage', 'agent': a} for a in agents]
        r.save(self.run, self.state)
        for name, argv, output in [('001', ['claude', '--model', 'requested', '--effort', 'high'], {'usage': {'input_tokens': 5, 'output_tokens': 2}, 'total_cost_usd': 0.2, 'modelUsage': {'observed': {'inputTokens': 5, 'costUSD': 0.2}}}),
                 ('002', ['claude', '--resume', 'session', '--model', 'requested'], {'usage': {'input_tokens': 20}, 'total_cost_usd': 0.8}),
                 ('003', ['codex', 'exec', 'resume', '--model', 'gpt-6.3-astra', '-c', 'model_reasoning_effort="max"'], None)]:
            call = self.run/'calls'/name
            r.write_new(call/'invocation.json', {'argv': argv})
            if name != '002':
                r.write_new(call/'process.json', {'elapsed_seconds': 2, 'exit_code': 1 if name == '003' else 0, 'interruption': None})
            r.write_new(call/'stdout.log', output if output is not None else
                        '{"type":"thread.started","thread_id":"thread"}\n{"type":"turn.completed","usage":{"input_tokens":8,"cached_input_tokens":4,"output_tokens":2,"reasoning_output_tokens":1}}\n')
        (self.run/'calls'/'empty').mkdir()
        report = r.compare_runs(self.run, self.comparison())['baseline']
        self.assertEqual(report['accepted_counts'], {'total': 8, 'cli': 2, 'external': 1, 'deterministic': 2, 'operator': 1, 'synthetic': 1, 'unclassified': 1})
        self.assertEqual(report['launch_attempt_count'], 3)
        self.assertEqual(report['provider_cli_time']['measured_count'], 2)
        self.assertEqual(report['provider_cli_time']['measured_elapsed_seconds'], 4)
        self.assertEqual(len(report['incomplete_calls']), 1)
        self.assertTrue(report['launch_attempts'][0]['settings_discrepancy'])
        self.assertEqual(len(report['telemetry']), 3)
        self.assertEqual(report['telemetry'][1]['incremental_accounting_scope'], 'unknown for resumed session')
        self.assertEqual(report['telemetry'][2]['thread_id'], 'thread')
        self.assertEqual(report['telemetry'][2]['event_position'], 2)
        self.assertIsNone(report['telemetry'][2]['total_cost_usd'])
        self.assertEqual(report['check_time']['recorded_count'], 1)
        self.assertNotIn('total_cost_usd', report)

    def test_malformed_optional_usage_stays_unavailable_and_json_valid(self):
        for value in ('NaN', 'Infinity', '1e999', '2,"input_tokens":3'):
            source = self.run/'calls'/'malformed'
            source.mkdir(parents=True, exist_ok=True)
            (source/'invocation.json').write_text(r.dumps({'argv': ['codex', 'exec']}))
            (source/'stdout.log').write_text('{"type":"turn.completed","usage":{"input_tokens":' + value + '}}\n')
            report = r.compare_runs(self.run, self.run)
            self.assertEqual(report['status'], 'COMPARABLE')
            self.assertEqual(report['baseline']['telemetry'], [])
            self.assertIsNotNone(report['baseline']['launch_attempts'][0]['usage_unavailable_reason'])
            r.parse_json(r.dumps(report))
        with self.assertRaises(r.ReviewError):
            r.parse_json('{"cost":1e999}')

    def test_comparison_decisions_and_optional_transport_stability(self):
        candidate = self.comparison()
        state = r.read_json(candidate/'state.json')
        state['requirements'] = self.state['requirements'] + '\nKeep the other choice.'
        r.save(candidate, state)
        call = candidate/'calls'/'added'
        r.write_new(call/'invocation.json', {'argv': []})
        path = call/'input-transport.json'
        report = r.compare_runs(self.run, candidate)
        self.assertEqual(report['status'], 'COMPARABLE')
        self.assertIn('effective_requirements', report['comparability']['context_differences'])
        state.pop('requirements')
        r.save(candidate, state)
        before = r.evidence_snapshot(candidate)
        data = dict(kind='file-bundle', canonical_bytes=900005, canonical_characters=900001,
                    wire_bytes=540, wire_characters=539)
        for value in (None, dict(data, wire_bytes=False), dict(data, wire_characters=1),
                      dict(data, canonical_characters=1), data):
            if value:
                path.write_text(r.dumps(value))
            report = r.compare_runs(self.run, candidate)
            self.assertEqual(report['status'], 'COMPARABLE')
            self.assertIsNone(report['candidate']['effective_requirements'])
            transport = next(a['transport'] for a in report['candidate']['launch_attempts']
                             if a['source'] == 'calls/added/invocation.json')
            if value == data:
                self.assertEqual(transport, dict(data, source='calls/added/input-transport.json'))
            else:
                self.assertIn('unavailable_reason', transport)
        collect = r.run_comparison_evidence
        for mutation in (path.unlink, lambda: path.write_text(r.dumps(data)), lambda: path.write_text('{}')):
            def change(run, snapshot):
                result = collect(run, snapshot)
                if run == candidate:
                    mutation()
                return result
            with patch.object(r, 'run_comparison_evidence', side_effect=change):
                self.assertEqual(r.compare_runs(self.run, candidate)['status'], 'UNKNOWN')
            self.assertEqual(before, r.evidence_snapshot(candidate))

    def test_comparison_changing_evidence_unknown(self):
        candidate = self.comparison()
        collect = r.run_comparison_evidence
        def change(run, snapshot):
            value = collect(run, snapshot)
            if run == candidate:
                r.write_new(run/'calls'/'added'/'invocation.json', {'argv': []})
            return value
        with patch.object(r, 'run_comparison_evidence', side_effect=change):
            self.assertEqual(r.compare_runs(self.run, candidate)['status'], 'UNKNOWN')

    def test_collectors_single_json_and_exit_codes(self):
        for status, code in [('PASS', 0), ('BLOCKED', 1), ('UNKNOWN', 2)]:
            with patch.object(r, 'delivery_evidence', return_value={'status': status}), patch.object(sys, 'argv', ['review_cli.py', 'delivery-evidence', str(self.run), '--pr', PR]), patch('sys.stdout', io.StringIO()) as output, self.assertRaises(SystemExit) as result:
                r.main()
            self.assertEqual(result.exception.code, code)
            self.assertEqual(json.loads(output.getvalue())['status'], status)
        candidate = self.comparison()
        for status, code in [('COMPARABLE', 0), ('NOT_COMPARABLE', 1), ('UNKNOWN', 2)]:
            with patch.object(r, 'compare_runs', return_value={'status': status}), patch.object(sys, 'argv', ['review_cli.py', 'compare-runs', str(self.run), str(candidate)]), patch('sys.stdout', io.StringIO()) as output, self.assertRaises(SystemExit) as result:
                r.main()
            self.assertEqual(result.exception.code, code)
            self.assertEqual(json.loads(output.getvalue())['status'], status)
