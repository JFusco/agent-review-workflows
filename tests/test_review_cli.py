import argparse
import copy
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import signal
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('review_cli', ROOT / 'scripts/review_cli.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def finding():
    return {'id': 'FIND-001', 'severity': 'WARN', 'location': 'calculator.py:5',
            'evidence': 'For [2,4], dividing 6 by 3 returns 2.', 'correction_recommended': 'Divide by the number of values.',
            'acceptance_check': 'average([2,4]) == 3', 'disposition': 'OPEN', 'rationale': '',
            'verification_status': 'UNVERIFIED', 'verification_evidence': []}


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        runtime_config_patch = patch.object(r, 'RUNTIME_CONFIG', self.root/'runtime.local.json')
        runtime_config_patch.start()
        self.addCleanup(runtime_config_patch.stop)
        self.lock_root = self.root / 'locks'
        self.lock_root.mkdir()
        lock_root_patch = patch.object(r, 'LOCK_ROOT', self.lock_root)
        lock_root_patch.start()
        self.addCleanup(lock_root_patch.stop)
        cli_environment = patch.dict(os.environ, {
            'AGENT_REVIEW_CODEX_BIN': sys.executable,
            'AGENT_REVIEW_CLAUDE_BIN': sys.executable,
        })
        cli_environment.start()
        self.addCleanup(cli_environment.stop)
        self.project = self.root / 'project'
        self.project.mkdir()
        buggy_calculator = (ROOT/'tests/fixtures/calculator.py').read_text()
        (self.project/'calculator.py').write_text(buggy_calculator.replace('(len(values) + 1)', 'len(values)'))
        (self.project/'test_calculator.py').write_text((ROOT/'tests/fixtures/test_calculator.py').read_text())
        (self.project / '.gitignore').write_text('__pycache__/\n')
        subprocess.run(['git', 'init', '-q', str(self.project)], check=True)
        subprocess.run(['git', '-C', str(self.project), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(self.project), '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Fixture'], check=True)
        (self.project/'calculator.py').write_text(buggy_calculator)
        self.args = argparse.Namespace(project=str(self.project), mode='implementation', scope=['calculator.py','test_calculator.py'],
                    requirements=str(ROOT/'tests/fixtures/requirements.md'), plan=None, runs_dir=str(self.root/'runs'),
                    base='HEAD', timeout=60, check=[f'{sys.executable} -m unittest -v'])
        self.run, self.state = r.initialize(self.args)
        # These regression fixtures retain the saved version-2 coordinator contract.
        self.state['schema_version'] = 2
        r.save(self.run, self.state)

    def response(self, fs=None):
        findings = copy.deepcopy(self.state['findings'] if fs is None else fs)
        return {'run_id': self.state['run_id'], 'target_fingerprint': self.state['target_fingerprint'],
                'handoff_revision': self.state['handoff_revision'],
                'stage': self.state['stage'], 'summary': 'Fixture result, not provider evidence.',
                'findings': findings, 'plan_markdown': None}

    def repair_response(self, rationale='Scoped repair completed; independent recheck is required.'):
        return {'implementation_response_version': 2, 'run_id': self.state['run_id'],
                'target_fingerprint': self.state['target_fingerprint'],
                'handoff_revision': self.state['handoff_revision'], 'stage': self.state['stage'],
                'summary': 'Fixture repair result, not provider evidence.',
                'assessments': [{'id': item['id'], 'rationale': rationale}
                                for item in self.state['findings'] if item['disposition'] == 'ACCEPTED']}

    def accept(self, data):
        who = r.role(self.state)
        model, effort = r.agent_settings(self.state, who)
        r.accept(self.run, self.state, data,
                 {'model': model, 'effort': effort, 'observed': {'source': 'fixture'}})

    def use_passing_check(self):
        self.state['check_commands'] = [[sys.executable, '-c', 'pass']]
        r.perform_checks(self.run, self.state)

    def start_diff(self):
        args = copy.deepcopy(self.args)
        args.mode = 'diff'
        args.runs_dir = str(self.root/'diff-runs')
        self.run, self.state = r.initialize(args)

    def reported_diff(self):
        self.start_diff()
        r.perform_checks(self.run, self.state)
        self.accept(self.response([]))
        self.accept(self.response([]))
        self.assertEqual(self.state['status'], 'reported')

    def commit_fixture(self, *paths):
        subprocess.run(['git', '-C', str(self.project), 'add', '--', *paths], check=True)
        subprocess.run(['git', '-C', str(self.project), '-c', 'user.name=Fixture',
                        '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Reviewed'], check=True)
        return subprocess.run(['git', '-C', str(self.project), 'rev-parse', 'HEAD'],
                              check=True, capture_output=True, text=True).stdout.strip()

    def to_repair(self):
        self.accept(self.response([finding()]))
        data=self.response()
        data['findings'][0].update(disposition='ACCEPTED', rationale='Coordinator accepts the defect for repair.')
        self.accept(data)
        self.assertEqual(self.state['stage'], 'repair')

    def test_timeout_default_and_explicit_override(self):
        parser = r.build_parser()
        args = parser.parse_args(['start', 'plan', '--requirements', 'requirements.md'])
        self.assertEqual(args.timeout, 1800)
        args = parser.parse_args(['start', 'plan', '--requirements', 'requirements.md', '--timeout', '14400'])
        self.assertEqual(args.timeout, 14400)
        self.assertIsNone(parser.parse_args(['retry', 'run']).timeout)

    def test_fallback_config_freezes_and_old_runs_do_not_gain_candidates(self):
        config = {'skills': {'review-implementation': {'reviewer': {'fallbacks': [
            {'provider': 'codex', 'model': 'gpt-explicit', 'effort': 'high'}]},
            'coordinator': {'fallbacks': []}}}}
        r.RUNTIME_CONFIG.write_text(json.dumps(config))
        run, state = r.initialize(copy.deepcopy(self.args))
        r.RUNTIME_CONFIG.unlink()
        self.assertEqual(state['agent_fallbacks']['reviewer'][0]['model'], 'gpt-explicit')
        self.assertEqual(state['agent_fallbacks']['coordinator'], [])
        self.assertEqual(r.read_json(run/'original.json')['agent_fallbacks'], state['agent_fallbacks'])
        self.assertEqual(r.packet(state)['agent_fallbacks'], state['agent_fallbacks'])
        state.pop('agent_fallbacks')
        self.assertFalse(r.select_fallback(run, state, run, 'fixture capacity failure'))

    def test_malformed_fallback_config(self):
        for role_name, candidates in (
            ('reviewer', {}), ('reviewer', [None]), ('reviewer', [{'model': 'gpt-test'}]),
            ('reviewer', [{'provider': 'unknown', 'model': 'x', 'effort': 'high'}]),
            ('reviewer', [{'provider': 'claude', 'model': 'x', 'effort': 'ultra'}]),
            ('reviewer', [{'provider': 'codex', 'model': ' ', 'effort': 'high'}]),
            ('reviewer', [r.DEFAULT_FALLBACKS['reviewer'][0]] * 2),
            ('reviewer', [r.DEFAULT_FALLBACKS['reviewer'][0]] * 3),
            ('coordinator', [{'provider': 'claude', 'model': 'x', 'effort': 'high'}]),
            ('implementer', r.DEFAULT_FALLBACKS['reviewer']),
        ):
            with self.subTest(role=role_name, candidates=candidates), self.assertRaises(r.ReviewError):
                r.validate_runtime_config({'skills': {'review-implementation': {
                    role_name: {'fallbacks': candidates}}}})

    def test_capacity_failure_classification(self):
        for message in ('model_not_found', 'Model x is not available', 'rate limit exceeded',
                        'usage limit reached', 'quota exhausted', 'token budget exceeded',
                        'out of tokens', 'context_length_exceeded', 'overloaded_error',
                        'Incomplete response returned, reason: max_output_tokens'):
            with self.subTest(message=message):
                self.assertTrue(r.capacity_failure(self.run, message))
        for message in ('permission denied: rate limit', 'unauthorized model not found',
                        'sandbox error', 'invalid schema', 'network connection refused',
                        'authentication required', 'unexpected model usage',
                        'test asserts an incomplete response; see max_output_tokens docs'):
            with self.subTest(message=message):
                self.assertFalse(r.capacity_failure(self.run, message))

    def test_readonly_fallback_preserves_packet_and_uses_fresh_session(self):
        self.use_passing_check()
        self.state['stage'] = 'adjudicate'
        self.state['findings'] = [finding()]
        self.state['sessions']['astra'] = '11111111-1111-4111-8111-111111111111'
        before = r.packet(self.state)
        calls = []
        def execute(argv, cwd, content, call_dir, timeout):
            calls.append((argv, content))
            if len(calls) == 1:
                raise r.ProviderCallError('fixture timeout')
        def extract(state, call_dir):
            return self.response(), '22222222-2222-4222-8222-222222222222', {
                **r.agent_candidate(state, 'astra'), 'observed': {'source': 'fixture'}}
        with patch.object(r, 'execute_process', side_effect=execute), \
                patch.object(r, 'extract_response', side_effect=extract), patch.object(r, 'accept') as accept:
            r.advance(self.run, self.state)
        self.assertEqual(len(calls), 2)
        self.assertNotIn('resume', calls[0][0])
        self.assertNotIn('resume', calls[1][0])
        self.assertIn('gpt-6.2-sol', calls[1][0])
        self.assertIn('sandbox_mode="read-only"', calls[1][0])
        self.assertEqual(self.state['findings'], before['findings'])
        self.assertEqual(self.state['handoff_revision'], before['handoff_revision'])
        self.assertEqual(self.state['target_fingerprint'], before['target_fingerprint'])
        self.assertEqual(self.state['fallback_history'][0]['previous_session'],
                         '11111111-1111-4111-8111-111111111111')
        accept.assert_called_once()
        self.assertIn('Fallback at adjudicate', (self.run/'handoff.md').read_text())
        saved = r.read_json(self.run/'state.json')
        self.assertEqual(r.agent_settings(saved, 'astra'), ('gpt-6.2-sol', 'xhigh'))

    def test_fallback_exhaustion_blocks_and_retry_does_not_restart_chain(self):
        self.use_passing_check()
        self.state['stage'] = 'adjudicate'
        with patch.object(r, 'execute_process', side_effect=r.ProviderCallError('fixture capacity')) as execute:
            with self.assertRaises(r.ProviderCallError):
                r.advance(self.run, self.state)
            self.assertEqual(execute.call_count, 2)
            self.assertEqual(self.state['status'], 'blocked')
            self.assertEqual(len(self.state['fallback_history']), 1)
            self.state['status'] = 'ready'
            with self.assertRaises(r.ProviderCallError):
                r.advance(self.run, self.state)
            self.assertEqual(execute.call_count, 3)
            self.assertEqual(len(self.state['fallback_history']), 1)

    def test_host_reviewer_stops_before_codex_fallback_dispatch(self):
        self.assertEqual(r.read_json(self.run/'original.json')['agent_fallbacks']['reviewer'], [
            {'provider': 'codex', 'model': 'gpt-6.3-astra', 'effort': 'high'},
        ])
        self.use_passing_check()
        with patch.object(r, 'assert_claude_auth'), \
                patch.object(r, 'execute_process', side_effect=r.ProviderCallError('fixture limit')) as execute:
            with self.assertRaisesRegex(r.ReviewError, 'resume in the sandbox'):
                r.advance(self.run, self.state, reviewer_only=True)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(self.state['status'], 'ready')
        self.assertEqual(r.agent_provider(self.state), 'codex')
        argv = r.cli_argv(self.state, self.run)
        self.assertEqual(argv[argv.index('--model') + 1], 'gpt-6.3-astra')
        self.assertIn('model_reasoning_effort="high"', argv)
        self.assertIn('sandbox_mode="read-only"', argv)
        self.assertNotIn('resume', argv)

    def test_fallback_does_not_replay_writer_or_invalid_response(self):
        self.use_passing_check()
        self.state['stage'] = 'adjudicate'
        with patch.object(r, 'execute_process'), \
                patch.object(r, 'extract_response', side_effect=r.ReviewError('invalid handoff')):
            with self.assertRaises(r.HandoffResponseError):
                r.advance(self.run, self.state)
        self.assertEqual(self.state['fallback_history'], [])
        self.state.update(stage='review', status='ready')
        self.to_repair()
        with patch.object(r, 'assert_claude_auth'), \
                patch.object(r, 'execute_process', side_effect=r.ProviderCallError('fixture timeout')) as execute:
            with self.assertRaises(r.ProviderCallError):
                r.advance(self.run, self.state)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(self.state['status'], 'interrupted')
        self.assertEqual(self.state['fallback_history'], [])

    def test_fallback_rejects_changed_target(self):
        self.use_passing_check()
        self.state['stage'] = 'adjudicate'
        def changed(*args):
            (self.project/'calculator.py').write_text('unexpected change')
            raise r.ProviderCallError('fixture timeout')
        with patch.object(r, 'execute_process', side_effect=changed) as execute:
            with self.assertRaisesRegex(r.ReviewError, 'changed'):
                r.advance(self.run, self.state)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(self.state['fallback_history'], [])

    def test_fallback_rejects_changed_original_packet_version_before_launch(self):
        self.use_passing_check()
        self.state['stage'] = 'adjudicate'
        revision = self.state['handoff_revision']
        original = self.run/'original.json'

        def fail(argv, cwd, content, call_dir, timeout):
            r.write_new(call_dir/'invocation.json', {'argv': argv})
            r.save_text(original, r.dumps(dict(r.read_json(original), packet_version=1)))
            raise r.ProviderCallError('Fixture timeout')

        with patch.object(r, 'execute_process', side_effect=fail) as execute, \
                patch.object(r, 'accept') as accept, self.assertRaisesRegex(r.ReviewError, 'disagrees'):
            r.advance(self.run, self.state)
        execute.assert_called_once()
        accept.assert_not_called()
        first_call, = (self.run/'calls').iterdir()
        self.assertEqual(r.read_json(first_call/'invocation.json')['argv'], execute.call_args.args[0])
        self.assertEqual(r.read_json(self.run/'state.json')['handoff_revision'], revision)

    def test_live_process_and_interruption_do_not_fall_back(self):
        self.use_passing_check()
        call = self.root/'live-call'
        call.mkdir()
        r.write_new(call/'started.json', {'process_group': 12345})
        with patch.object(r, 'group_alive', return_value=True), self.assertRaisesRegex(r.ReviewError, 'still active'):
            r.select_fallback(self.run, self.state, call, 'fixture timeout')
        self.state['stage'] = 'adjudicate'
        with patch.object(r, 'execute_process', side_effect=KeyboardInterrupt()) as execute:
            with self.assertRaises(KeyboardInterrupt):
                r.advance(self.run, self.state)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(self.state['status'], 'blocked')
        self.assertEqual(self.state['fallback_history'], [])

    def test_actual_timeout_is_classified_and_receipt_is_retained(self):
        call = self.root/'timeout-call'
        call.mkdir()
        with self.assertRaises(r.ProviderCallError):
            r.execute_process([sys.executable, '-c', 'import time; time.sleep(30)'],
                              self.root, '', call, 0.05)
        self.assertEqual(r.read_json(call/'process.json')['interruption'], 'TimeoutExpired')
        self.assertFalse(r.group_alive(r.read_json(call/'started.json')['process_group']))
        next_call = self.root/'failed-call'
        next_call.mkdir()
        with self.assertRaises(r.ProviderCallError):
            r.execute_process([sys.executable, '-c',
                               'import sys; print("rate limit exceeded", file=sys.stderr); sys.exit(1)'],
                              self.root, '', next_call, 10)

    def test_provider_error_envelopes_allow_capacity_only(self):
        call = self.root/'error-call'
        call.mkdir()
        for message, error in [('rate limit exceeded', r.ProviderCallError),
                               ('permission denied', r.ReviewError)]:
            (call/'stdout.log').write_text(json.dumps({'is_error': True, 'result': message}))
            with self.subTest(message=message), self.assertRaises(error):
                r.extract_response(self.state, call)
        self.state['agent_selections']['opus'] = 1
        (call/'stdout.log').write_text(json.dumps({'type': 'turn.failed', 'error': {'message': 'usage limit reached'}}))
        with self.assertRaises(r.ProviderCallError):
            r.extract_response(self.state, call)

    def test_schema_valid(self):
        r.Draft202012Validator.check_schema(r.SCHEMA)
        r.validate_response(self.state, self.response([finding()]))

    def test_invalid_handoffs_fail(self):
        base=self.response([finding()])
        mutations=[lambda x:x.update(run_id='wrong'), lambda x:x.update(target_fingerprint='0'*64),
                   lambda x:x.update(stage='repair'), lambda x:x.update(unexpected=True),
                   lambda x:x['findings'].append(copy.deepcopy(x['findings'][0])),
                   lambda x:x['findings'][0].update(evidence='   '), lambda x:x['findings'][0].pop('correction_recommended'),
                   lambda x:x['findings'][0].update(verification_status='PASSED'),
                   lambda x:x['findings'][0].update(disposition='ACCEPTED')]
        for mutate in mutations:
            data=copy.deepcopy(base)
            mutate(data)
            with self.subTest(data=data), self.assertRaises(r.ReviewError):
                r.validate_response(self.state, data)
        self.assertEqual(self.state['stage'], 'review')
        self.assertEqual(self.state['ledger'], [])

    def test_new_implementation_findings_require_scoped_locations(self):
        for location in ('calculator.py', 'calculator.py:5', 'calculator.py:5-8'):
            with self.subTest(valid=location):
                item = finding()
                item['location'] = location
                r.validate_response(self.state, self.response([item]))
        for location in ('N/A', 'unrelated.py:1', 'calculator.py:0', 'calculator.py:8-5'):
            with self.subTest(invalid=location):
                item = finding()
                item['location'] = location
                with self.assertRaisesRegex(r.ReviewError, 'scoped project-relative file location'):
                    r.validate_response(self.state, self.response([item]))

    def test_existing_finding_definition_is_immutable(self):
        self.accept(self.response([finding()]))
        data = self.response()
        data['findings'] = copy.deepcopy(self.state['findings'])
        data['findings'][0].update(
            disposition='ACCEPTED', rationale='Recommendation with altered evidence.', evidence='Rewritten evidence.',
        )
        with self.assertRaisesRegex(r.ReviewError, 'definitions are immutable'):
            r.validate_response(self.state, data)

    def test_reviewer_packet_contains_requirements_diff_and_check_receipt(self):
        r.perform_checks(self.run, self.state)
        current = r.packet(self.state)
        self.assertEqual(current['requirements'], (ROOT/'tests/fixtures/requirements.md').read_text())
        self.assertIn('diff --git a/calculator.py b/calculator.py', current['target']['diff'])
        self.assertEqual(current['target']['files']['calculator.py'], (ROOT/'tests/fixtures/calculator.py').read_text())
        self.assertEqual(current['findings'], [])
        self.assertEqual(current['decision_ledger'], [])
        self.assertEqual(len(current['checks']), 1)
        self.assertEqual(current['checks'][0]['argv'], self.state['check_commands'][0])
        self.assertNotEqual(current['checks'][0]['exit_code'], 0)
        self.assertIn('FAILED', current['checks'][0]['output'])
        self.assertEqual(current['checks'][0]['target_fingerprint'], self.state['target_fingerprint'])
        self.assertIn('actual target diff', r.prompt(self.state))
        self.assertIn('pragmatic, minimalist senior software architect', r.prompt(self.state))
        self.assertIn('unit tests only for critical logic, edge cases, and high-risk boundaries',
                      r.prompt(self.state))

    def test_duplicate_json_keys_rejected(self):
        p=self.root/'duplicate.json'
        p.write_text('{"a":1,"a":2}')
        with self.assertRaises(r.ReviewError): r.read_json(p)

    def test_drift_rejected(self):
        (self.project/'calculator.py').write_text('changed')
        with self.assertRaises(r.ReviewError): r.assert_fresh(self.state)

    def test_implementation_evidence_preflight_fails_before_run_creation(self):
        cases = [
            ('missing-base', {'base': None}, 'explicit --base'),
            ('invalid-base', {'base': 'missing-ref'}, 'local commit'),
            ('missing-check', {'check': []}, 'at least one explicit --check'),
        ]
        for name, changes, message in cases:
            with self.subTest(name=name):
                args = copy.deepcopy(self.args)
                args.runs_dir = str(self.root/f'{name}-runs')
                for field, value in changes.items():
                    setattr(args, field, value)
                with self.assertRaisesRegex(r.ReviewError, message):
                    r.initialize(args)
                self.assertFalse(Path(args.runs_dir).exists())

        clean = subprocess.run(
            ['git', '-C', str(self.project), 'show', 'HEAD:calculator.py'],
            check=True, capture_output=True, text=True,
        ).stdout
        (self.project/'calculator.py').write_text(clean)
        args = copy.deepcopy(self.args)
        args.runs_dir = str(self.root/'empty-diff-runs')
        with self.assertRaisesRegex(r.ReviewError, 'nonempty scoped diff'):
            r.initialize(args)
        self.assertFalse(Path(args.runs_dir).exists())

    def test_diff_preflight_and_frozen_readonly_profile(self):
        for name, changes, message in (
                ('base', {'base': None}, 'explicit --base'),
                ('scope', {'scope': []}, 'explicit --scope'),
                ('checks', {'check': []}, 'at least one explicit --check'),
                ('invalid-base', {'base': 'missing-ref'}, 'local commit')):
            with self.subTest(name=name):
                args = copy.deepcopy(self.args)
                args.mode = 'diff'
                args.runs_dir = str(self.root/f'diff-{name}')
                for field, value in changes.items():
                    setattr(args, field, value)
                with self.assertRaisesRegex(r.ReviewError, message):
                    r.initialize(args)
                self.assertFalse(Path(args.runs_dir).exists())
        args = copy.deepcopy(self.args)
        args.mode = 'diff'
        args.implementer_model = 'gpt-6-sol'
        with self.assertRaisesRegex(r.ReviewError, 'do not have an implementer'):
            r.initialize(args)
        original = subprocess.run(
            ['git', '-C', str(self.project), 'show', 'HEAD:calculator.py'],
            check=True, capture_output=True, text=True,
        ).stdout
        (self.project/'calculator.py').write_text(original)
        args.implementer_model = None
        args.runs_dir = str(self.root/'diff-empty')
        with self.assertRaisesRegex(r.ReviewError, 'nonempty scoped diff'):
            r.initialize(args)
        self.assertFalse(Path(args.runs_dir).exists())
        (self.project/'calculator.py').write_text((ROOT/'tests/fixtures/calculator.py').read_text())
        self.start_diff()
        self.assertEqual(set(self.state['agent_profile']), {'reviewer', 'coordinator'})
        self.assertEqual(self.state['agent_profile']['reviewer'],
                         {'model': 'claude-opus-5-6', 'effort': 'high'})
        self.assertEqual(self.state['implementation_evidence_version'], 2)
        self.assertNotIn('implementation_response_version', self.state)
        self.assertIn('diff --git', r.target(self.state)['diff'])
        self.state['stage'] = 'adjudicate'
        argv = r.cli_argv(self.state, self.run/'calls')
        self.assertIn('sandbox_mode="read-only"', argv)
        self.assertNotIn('implementer recommendation', r.prompt(self.state).lower())

    def test_diff_reports_accepted_finding_and_failed_check_without_repair(self):
        self.start_diff()
        r.perform_checks(self.run, self.state)
        self.assertFalse(r.checks_pass(self.state))
        self.accept(self.response([finding()]))
        self.assertEqual(self.state['stage'], 'adjudicate')
        decision = self.response()
        decision['findings'][0].update(disposition='ACCEPTED', rationale='Defect is supported by the scoped diff.')
        self.accept(decision)
        self.assertEqual((self.state['stage'], self.state['status'], self.state['round']),
                         ('adjudicate', 'reported', 0))
        self.assertEqual([entry['stage'] for entry in self.state['ledger']], ['review', 'adjudicate'])
        self.assertEqual(self.state['findings'][0]['verification_status'], 'UNVERIFIED')
        artifact = r.read_json(self.run/'artifacts/revision-002.json')
        self.assertEqual(artifact['checks'], self.state['checks'])
        self.assertNotIn('repair_lock', artifact)
        report = (self.run/'final.md').read_text()
        self.assertIn('Status: reported', report)
        self.assertIn('exit 1', report)
        self.assertIn('FIND-001', report)
        self.assertIn('Verification: UNVERIFIED', report)
        with self.assertRaisesRegex(r.ReviewError, 'reported'):
            r.advance(self.run, self.state)
        with self.assertRaisesRegex(r.ReviewError, 'read-only recoverable'):
            r.rerun_checks(self.run, self.state)
        (self.project/'calculator.py').write_text('changed after report\n')
        r.render(self.run, self.state)
        self.assertEqual((self.run/'final.md').read_text(), report)
        self.assertIn('diff --git', (self.run/'handoff.md').read_text())

    def test_diff_empty_rejected_and_pending_outcomes(self):
        for outcome in ('empty', 'rejected', 'pending'):
            with self.subTest(outcome=outcome):
                self.start_diff()
                r.perform_checks(self.run, self.state)
                self.accept(self.response([] if outcome == 'empty' else [finding()]))
                decision = self.response()
                if outcome != 'empty':
                    decision['findings'][0].update(
                        disposition='PENDING_USER' if outcome == 'pending' else 'REJECTED',
                        rationale='Decision requires user input.' if outcome == 'pending' else
                                  'The scoped source does not support this finding.',
                    )
                self.accept(decision)
                self.assertEqual(self.state['status'], 'needs_user' if outcome == 'pending' else 'reported')
                self.assertEqual(self.state['stage'], 'adjudicate')

    def test_diff_rejects_unverified_claims_and_recovers_partial_checks(self):
        self.start_diff()
        bad = finding()
        bad['verification_status'] = 'FAILED'
        with self.assertRaisesRegex(r.ReviewError, 'UNVERIFIED'):
            r.validate_response(self.state, self.response([bad]))
        bad = finding()
        bad['location'] = 'unrelated.py:1'
        with self.assertRaisesRegex(r.ReviewError, 'scoped project-relative'):
            r.validate_response(self.state, self.response([bad]))
        self.state['check_commands'] = [[sys.executable, '-c', 'pass'],
                                        [sys.executable, '-c', 'pass']]
        r.perform_checks(self.run, self.state)
        self.state['checks'].pop()
        with patch.object(r, 'assert_claude_auth', side_effect=r.ReviewError('Auth preflight stop')):
            with self.assertRaisesRegex(r.ReviewError, 'Auth preflight stop'):
                r.advance(self.run, self.state)
        self.assertTrue(r.diff_checks_current(self.state))
        self.assertEqual(len(self.state['checks']), 2)
        self.assertEqual(len(list((self.run/'checks').glob('*.json'))), 4)

    def test_diff_accepted_report_survives_view_failure(self):
        self.start_diff()
        r.perform_checks(self.run, self.state)
        self.accept(self.response([finding()]))
        decision = self.response()
        decision['findings'][0].update(disposition='REJECTED', rationale='Fixture finding is unsupported.')
        with patch.object(r, 'render', side_effect=OSError('view failed')):
            with self.assertRaisesRegex(OSError, 'view failed'):
                self.accept(decision)
        saved = r.read_json(self.run/'state.json')
        self.assertEqual(saved['status'], 'reported')
        self.assertEqual(len(saved['ledger']), 2)
        r.render(self.run, saved)
        self.assertIn('REJECTED', (self.run/'final.md').read_text())

    def test_verify_target_accepts_committed_diff_with_reordered_addition_and_forward_base(self):
        (self.project/'added.py').write_text('value = 1\n')
        self.args.scope.append('added.py')
        self.reported_diff()
        accepted_diff = r.read_json(self.run/'artifacts/revision-002.json')['target']['diff']
        head = self.commit_fixture('calculator.py', 'added.py')
        self.assertNotEqual(r.target(self.state)['diff'], accepted_diff)
        base_tree = subprocess.run(['git', '-C', str(self.project), 'rev-parse',
                                    self.state['base'] + '^{tree}'], check=True,
                                   capture_output=True, text=True).stdout.strip()
        forward_base = subprocess.run(['git', '-C', str(self.project), '-c', 'user.name=Fixture',
                                       '-c', 'user.email=fixture@example.invalid',
                                       'commit-tree', base_tree, '-p', self.state['base']],
                                      input='Forward base\n', check=True, capture_output=True,
                                      text=True).stdout.strip()
        before = {p.relative_to(self.run).as_posix(): p.read_bytes()
                  for p in self.run.rglob('*') if p.is_file()}
        project_before = r.inventory(self.project)
        report = r.verify_target(self.run, head, forward_base)
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual({item['status'] for item in report['conditions'].values()}, {'PASS'})
        self.assertEqual(before, {p.relative_to(self.run).as_posix(): p.read_bytes()
                                  for p in self.run.rglob('*') if p.is_file()})
        self.assertEqual(project_before, r.inventory(self.project))
        cli = subprocess.run([sys.executable, str(ROOT/'scripts/review_cli.py'), 'verify-target',
                              str(self.run), '--head', head, '--pr-base', forward_base],
                             capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertEqual(json.loads(cli.stdout)['status'], 'PASS')

    def test_verify_target_reports_wrong_head_dirty_mode_and_incompatible_ancestry(self):
        self.reported_diff()
        head = self.commit_fixture('calculator.py')
        base = self.state['base']
        wrong = r.verify_target(self.run, base, base)
        self.assertEqual(wrong['conditions']['head']['status'], 'BLOCKED')
        self.assertEqual(wrong['status'], 'BLOCKED')
        (self.project/'calculator.py').write_text('changed after review\n')
        dirty = r.verify_target(self.run, head, base)
        self.assertEqual(dirty['conditions']['clean_checkout']['status'], 'BLOCKED')
        self.assertEqual(dirty['conditions']['scoped_files']['status'], 'BLOCKED')
        (self.project/'calculator.py').write_text((ROOT/'tests/fixtures/calculator.py').read_text())
        (self.project/'calculator.py').chmod(0o755)
        mode = r.verify_target(self.run, head, base)
        self.assertEqual(mode['conditions']['check_context']['status'], 'BLOCKED')
        self.assertIn('calculator.py', mode['conditions']['check_context']['paths'])
        (self.project/'calculator.py').chmod(0o644)
        tree = subprocess.run(['git', '-C', str(self.project), 'rev-parse', 'HEAD^{tree}'],
                              check=True, capture_output=True, text=True).stdout.strip()
        unrelated = subprocess.run(['git', '-C', str(self.project), '-c', 'user.name=Fixture',
                                    '-c', 'user.email=fixture@example.invalid', 'commit-tree', tree],
                                   input='Unrelated\n', check=True, capture_output=True,
                                   text=True).stdout.strip()
        ancestry = r.verify_target(self.run, head, unrelated)
        self.assertEqual(ancestry['conditions']['ancestry']['status'], 'BLOCKED')
        self.assertEqual(ancestry['status'], 'BLOCKED')

    def test_verify_target_separates_unscoped_check_context_from_checkout_cleanliness(self):
        notes = self.project/'notes.txt'
        notes.write_text('Unrelated local note\n')
        self.reported_diff()
        head = self.commit_fixture('calculator.py')
        retained = r.verify_target(self.run, head, self.state['base'])
        self.assertEqual(retained['conditions']['clean_checkout']['status'], 'BLOCKED')
        self.assertEqual(retained['conditions']['check_context']['status'], 'PASS')
        notes.unlink()
        removed = r.verify_target(self.run, head, self.state['base'])
        self.assertEqual(removed['conditions']['clean_checkout']['status'], 'PASS')
        self.assertEqual(removed['conditions']['scoped_files']['status'], 'PASS')
        self.assertEqual(removed['conditions']['check_context']['status'], 'BLOCKED')
        self.assertEqual(removed['conditions']['check_context']['outside_scope'], ['notes.txt'])
        self.assertEqual(removed['status'], 'BLOCKED')

    def test_verify_target_rejects_extra_pr_path_and_missing_evidence(self):
        self.reported_diff()
        (self.project/'extra.txt').write_text('Not reviewed\n')
        head = self.commit_fixture('calculator.py', 'extra.txt')
        extra = r.verify_target(self.run, head, self.state['base'])
        self.assertEqual(extra['conditions']['changed_paths']['status'], 'BLOCKED')
        self.assertEqual(extra['conditions']['changed_paths']['outside_scope'], ['extra.txt'])
        (self.run/'artifacts/revision-002.json').unlink()
        missing = r.verify_target(self.run, head, self.state['base'])
        self.assertEqual(missing['conditions']['saved_snapshot']['status'], 'UNKNOWN')
        self.assertEqual(missing['status'], 'BLOCKED')
        self.assertEqual(missing['conditions']['changed_paths']['status'], 'BLOCKED')
        cli = subprocess.run([sys.executable, str(ROOT/'scripts/review_cli.py'), 'verify-target',
                              str(self.run), '--head', head, '--pr-base', self.state['base']],
                             capture_output=True, text=True)
        self.assertEqual(cli.returncode, 1, cli.stderr)
        self.assertEqual(json.loads(cli.stdout)['status'], 'BLOCKED')

    def test_verify_target_missing_artifact_without_known_blocker_is_unknown(self):
        self.reported_diff()
        head = self.commit_fixture('calculator.py')
        (self.run/'artifacts/revision-002.json').unlink()
        report = r.verify_target(self.run, head, self.state['base'])
        self.assertEqual(report['conditions']['saved_snapshot']['status'], 'UNKNOWN')
        self.assertEqual(report['status'], 'UNKNOWN')
        cli = subprocess.run([sys.executable, str(ROOT/'scripts/review_cli.py'), 'verify-target',
                              str(self.run), '--head', head, '--pr-base', self.state['base']],
                             capture_output=True, text=True)
        self.assertEqual(cli.returncode, 2, cli.stderr)
        self.assertEqual(json.loads(cli.stdout)['status'], 'UNKNOWN')

    def test_verify_target_known_snapshot_mismatch_precedes_unavailable_commit(self):
        self.reported_diff()
        artifact_path = self.run/'artifacts/revision-002.json'
        artifact = r.read_json(artifact_path)
        artifact['target_after'] = '0' * 64
        artifact_path.write_text(json.dumps(artifact))
        report = r.verify_target(self.run, '0' * 40, self.state['base'])
        self.assertEqual(report['conditions']['saved_snapshot']['status'], 'BLOCKED')
        self.assertEqual(report['conditions']['head']['status'], 'UNKNOWN')
        self.assertEqual(report['status'], 'BLOCKED')

    def test_verify_target_accepts_completed_implementation(self):
        self.use_passing_check()
        self.accept(self.response([]))
        self.accept(self.response())
        self.assertEqual(self.state['status'], 'complete')
        head = self.commit_fixture('calculator.py')
        self.assertEqual(r.verify_target(self.run, head, self.state['base'])['status'], 'PASS')

    def test_plan_start_remains_base_and_check_optional(self):
        args = copy.deepcopy(self.args)
        args.mode = 'plan'
        args.plan = str(ROOT/'tests/fixtures/sound-plan.md')
        args.base = None
        args.check = []
        args.runs_dir = str(self.root/'base-less-plan-runs')
        _, state = r.initialize(args)
        self.assertIsNone(state['base'])
        self.assertEqual(state['check_commands'], [])
        self.assertNotIn('implementation_evidence_version', state)
        original = r.read_json(Path(args.runs_dir)/state['run_id']/'original.json')
        self.assertNotIn('implementation_evidence_version', original)
        self.assertNotIn('check_commands', original)
        self.assertNotIn('actual target diff', r.prompt(state))

    def test_scoped_diff_includes_untracked_empty_and_deleted_files(self):
        (self.project/'added.py').write_text('VALUE = 1\n')
        (self.project/'empty.py').write_text('')
        (self.project/'unrelated.py').write_text('OUTSIDE = True\n')
        (self.project/'test_calculator.py').unlink()
        args = copy.deepcopy(self.args)
        args.scope = ['calculator.py', 'test_calculator.py', 'added.py', 'empty.py']
        args.runs_dir = str(self.root/'complete-diff-runs')
        _, state = r.initialize(args)
        current = r.target(state)
        expected_base = subprocess.run(
            ['git', '-C', str(self.project), 'rev-parse', 'HEAD'],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        self.assertEqual(current['base'], expected_base)
        self.assertIn('diff --git a/calculator.py b/calculator.py', current['diff'])
        self.assertIn('deleted file mode', current['diff'])
        self.assertIn('diff --git a/added.py b/added.py', current['diff'])
        self.assertIn('new file mode', current['diff'])
        self.assertIn('diff --git a/empty.py b/empty.py', current['diff'])
        self.assertNotIn('unrelated.py', current['diff'])
        self.assertIsNone(current['files']['test_calculator.py'])
        self.assertEqual(current['files']['empty.py'], '')
        self.assertEqual(state['requirements'], (ROOT/'tests/fixtures/requirements.md').read_text())

    def test_scoped_diff_matches_pathspec_characters_literally(self):
        (self.project/'i.py').write_text('OLD = 1\n')
        self.commit_fixture('i.py')
        (self.project/'i.py').write_text('NEW = 2\n')
        (self.project/'[id].py').write_text('VALUE = 1\n')
        args = copy.deepcopy(self.args)
        args.scope = ['[id].py']
        args.runs_dir = str(self.root/'literal-scope-runs')
        _, state = r.initialize(args)
        scoped = r.target(state)['diff']
        self.assertIn('diff --git a/[id].py b/[id].py', scoped)
        self.assertIn('new file mode', scoped)
        self.assertNotIn('diff --git a/i.py b/i.py', scoped)

    def test_initialize_rejects_symlinked_scope_parent(self):
        (self.project/'.gitignore').write_text('__pycache__/\nbuild/\n')
        (self.project/'build').mkdir()
        for alias, destination, leaf in (('gitlink', '.git', 'hooks/pre-commit'),
                                          ('buildlink', 'build', 'output.py')):
            with self.subTest(destination=destination):
                (self.project/alias).symlink_to(destination, target_is_directory=True)
                self.args.scope = [f'{alias}/{leaf}']
                with self.assertRaisesRegex(r.ReviewError, 'Scope escapes project or uses symlink'):
                    r.initialize(self.args)

    def test_freshness_rejects_ignored_symlinked_scope_parent(self):
        (self.project/'.gitignore').write_text('__pycache__/\nbuild/\nalias\n')
        (self.project/'build').mkdir()
        self.args.scope = ['calculator.py', 'alias/leaf.py']
        _, state = r.initialize(self.args)
        self.assertIsNotNone(r.target(state)['files']['calculator.py'])
        self.assertIsNone(r.target(state)['files']['alias/leaf.py'])
        r.assert_fresh(state)
        (self.project/'alias').symlink_to('build', target_is_directory=True)
        self.assertEqual(r.inventory(self.project), state['inventory'])
        with self.assertRaisesRegex(r.ReviewError, 'Scope escapes project or uses symlink'):
            r.target(state)
        with self.assertRaisesRegex(r.ReviewError, 'Scope escapes project or uses symlink'):
            r.assert_fresh(state)

    def test_no_readonly_writes(self):
        (self.project/'calculator.py').write_text('changed')
        with self.assertRaises(r.ReviewError): self.accept(self.response([]))

    def test_out_of_scope_writes_rejected(self):
        self.to_repair()
        (self.project/'unrelated.py').write_text('changed')
        with self.assertRaises(r.ReviewError): self.accept(self.repair_response())

    def test_implementation_cycle(self):
        self.to_repair()
        lock = self.state['ledger'][-1]['repair_lock']
        artifact = r.read_json(self.run/'artifacts/revision-002.json')
        self.assertEqual(artifact['repair_lock'], lock)
        self.assertEqual(r.packet(self.state)['repair_lock'], lock)
        self.assertEqual(lock['handoff_revision'], self.state['handoff_revision'])
        self.assertEqual(lock['target_fingerprint'], self.state['target_fingerprint'])
        self.assertEqual(lock['scope'], self.state['scope'])
        self.assertEqual(lock['checks'], self.state['check_commands'])
        self.assertEqual([item['id'] for item in lock['accepted_findings']], ['FIND-001'])
        handoff = (self.run/'handoff.md').read_text()
        self.assertIn('Repair lock:', handoff)
        self.assertIn('## Scoped diff', handoff)
        self.assertIn('```diff', handoff)
        self.assertIn('+    return sum(values) / (len(values) + 1)', handoff)
        p=self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(self.repair_response())
        self.assertEqual(self.state['checks'][0]['exit_code'],0)
        data=self.response()
        data['findings'][0].update(verification_status='PASSED', verification_evidence=['SOURCE:calculator.py','CHECK-1-1'], rationale='Current source and actual fixture check agree.')
        self.accept(data)
        self.assertEqual(self.state['stage'],'finalize')
        self.accept(self.response())
        self.assertEqual(self.state['status'],'complete')
        self.assertEqual([entry['stage'] for entry in self.state['ledger']],
                         ['review', 'adjudicate', 'repair', 'recheck', 'finalize'])
        artifacts=list((self.run/'artifacts').glob('*.json'))
        self.assertEqual(len(artifacts),5)
        last=json.loads(sorted(artifacts)[-1].read_text())
        self.assertEqual(last['parent_artifact_id'],'revision-004')
        self.assertTrue((self.run/'final.md').exists())
        repair_artifact = r.read_json(self.run/'artifacts/revision-003.json')
        self.assertNotIn('repair_lock', repair_artifact)
        self.assertEqual(repair_artifact['implementation_response_version'], 2)
        self.assertEqual(repair_artifact['submitted_response']['assessments'], [
            {'id': 'FIND-001', 'rationale': 'Scoped repair completed; independent recheck is required.'}])
        self.assertEqual(repair_artifact['response']['findings'][0]['evidence'], finding()['evidence'])

    def test_compact_repair_preserves_frozen_fields_and_rejected_findings(self):
        first, second = finding(), finding()
        second.update(id='FIND-002', location='test_calculator.py:4')
        self.accept(self.response([first, second]))
        decision = self.response()
        decision['findings'][0].update(disposition='ACCEPTED', rationale='Adjudicated numerical defect.')
        decision['findings'][1].update(disposition='REJECTED', rationale='The second concern is unsupported.')
        self.accept(decision)
        before = copy.deepcopy(self.state['findings'])
        schema = r.provider_schema(self.state)
        r.Draft202012Validator.check_schema(schema)
        self.assertEqual(set(schema['properties']), {
            'implementation_response_version', 'run_id', 'stage', 'handoff_revision',
            'target_fingerprint', 'summary', 'assessments'})
        self.assertEqual(schema['properties']['assessments']['items']['properties']['id']['enum'], ['FIND-001'])
        self.assertIn(r.dumps(schema), r.prompt(self.state))
        self.assertEqual(r.packet(self.state)['implementation_response_version'], 2)
        self.assertEqual(r.status_payload(self.run, self.state)['implementation_response_version'], 2)
        self.assertIn('Implementation response version: 2', (self.run/'handoff.md').read_text())
        self.assertEqual(r.read_json(self.run/'original.json')['implementation_response_version'], 2)
        submitted = self.repair_response('Corrected the divisor; independent verification is pending.')
        normalized = r.normalize_response(self.state, submitted)
        self.assertEqual(normalized['findings'][0]['rationale'], submitted['assessments'][0]['rationale'])
        for field in (*r.FINDING_DEFINITION_FIELDS, 'disposition', 'verification_status', 'verification_evidence'):
            self.assertEqual(normalized['findings'][0][field], before[0][field])
        self.assertEqual(normalized['findings'][1], before[1])
        self.assertEqual(self.state['findings'], before)
        p = self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(submitted)
        artifact = r.read_json(self.run/'artifacts/revision-003.json')
        self.assertEqual(artifact['submitted_response'], submitted)
        self.assertEqual(artifact['response']['findings'], self.state['findings'])
        self.assertEqual(self.state['findings'][1], before[1])
        self.assertEqual(self.state['ledger'][1]['finding_assessments'][0]['rationale'], before[0]['rationale'])

    def test_compact_repair_rejects_unowned_fields_ids_and_stale_envelopes(self):
        first, second = finding(), finding()
        second.update(id='FIND-002', location='test_calculator.py:4')
        self.accept(self.response([first, second]))
        decision = self.response()
        for item in decision['findings']:
            item.update(disposition='ACCEPTED', rationale='Both scoped defects are accepted.')
        self.accept(decision)
        good = self.repair_response()
        before = copy.deepcopy(self.state)
        artifacts = sorted((self.run/'artifacts').glob('*.json'))
        invalid = []
        for assessments in ([], good['assessments'][:1],
                            [good['assessments'][0], good['assessments'][0]],
                            list(reversed(good['assessments']))):
            invalid.append({**good, 'assessments': assessments})
        unknown = copy.deepcopy(good)
        unknown['assessments'][0]['id'] = 'FIND-099'
        invalid.append(unknown)
        for field, value in (('evidence', 'Paraphrased evidence.'),
                             ('correction_recommended', 'Already corrected.'),
                             ('acceptance_check', 'Weakened check.'),
                             ('disposition', 'REJECTED'), ('verification_status', 'UNVERIFIED'),
                             ('verification_evidence', ['SOURCE:calculator.py'])):
            bad = copy.deepcopy(good)
            bad['assessments'][0][field] = value
            with self.assertRaisesRegex(r.HandoffResponseError, 'FIND-001\\.' + field):
                self.accept(bad)
        for field, value in (('run_id', 'wrong'), ('stage', 'recheck'),
                             ('handoff_revision', 99), ('target_fingerprint', '0'*64),
                             ('implementation_response_version', 3)):
            invalid.append({**good, field: value})
        invalid.append({**good, 'findings': copy.deepcopy(self.state['findings'])})
        invalid.append({**good, 'plan_markdown': None})
        missing_rationale = copy.deepcopy(good)
        del missing_rationale['assessments'][0]['rationale']
        invalid.append(missing_rationale)
        blank_rationale = copy.deepcopy(good)
        blank_rationale['assessments'][0]['rationale'] = '   '
        invalid.append(blank_rationale)
        for bad in invalid:
            with self.assertRaises(r.HandoffResponseError):
                self.accept(bad)
        self.assertEqual(self.state, before)
        self.assertEqual(sorted((self.run/'artifacts').glob('*.json')), artifacts)

    def test_rejected_post_write_response_requires_inspected_reconciliation(self):
        self.use_passing_check()
        self.to_repair()
        bad = self.repair_response()
        bad['assessments'][0]['evidence'] = 'Paraphrased after implementation.'
        p = self.project/'calculator.py'
        config = {'model': r.agent_settings(self.state, 'sol')[0], 'effort': r.agent_settings(self.state, 'sol')[1],
                  'observed': {'source': 'fixture'}}

        def writer(_argv, _cwd, _content, _call_dir, _timeout):
            p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))

        with patch.object(r, 'assert_claude_auth'), \
                patch.object(r, 'execute_process', side_effect=writer) as execute, \
                patch.object(r, 'extract_response', return_value=(bad, None, config)):
            with self.assertRaisesRegex(r.HandoffResponseError, 'FIND-001.evidence'):
                r.advance(self.run, self.state)
        execute.assert_called_once()
        self.assertIn('return sum(values) / len(values)', p.read_text())
        self.assertEqual((self.state['status'], self.state['stage'], self.state['round']),
                         ('interrupted', 'repair', 0))
        self.assertIn('Repair response rejected after writer exit', self.state['error'])
        self.assertNotIn('response_corrections', self.state)
        self.assertIn('Inspect scoped changes and use reconcile', self.state['error'])
        self.assertEqual(len(self.state['ledger']), 2)
        self.assertFalse((self.run/'artifacts/revision-003.json').exists())
        with self.assertRaises(r.ReviewError):
            r.advance(self.run, self.state)
        r.reconcile(self.run, self.state, 'Inspected the scoped divisor correction after response rejection.')
        self.assertEqual((self.state['stage'], self.state['round']), ('recheck', 1))
        self.assertEqual([entry['stage'] for entry in self.state['ledger']],
                         ['review', 'adjudicate', 'reconcile'])

    def test_repair_execution_failure_has_distinct_diagnostic(self):
        self.use_passing_check()
        self.to_repair()
        with patch.object(r, 'assert_claude_auth'), \
                patch.object(r, 'execute_process', side_effect=r.ReviewError('Agent exited 1')):
            with self.assertRaisesRegex(r.ReviewError, 'Agent exited 1'):
                r.advance(self.run, self.state)
        self.assertEqual((self.state['stage'], self.state['status']), ('repair', 'interrupted'))
        self.assertEqual(self.state['error'], 'Agent exited 1')
        self.assertEqual(len(self.state['ledger']), 2)

    def test_repair_lock_rejects_missing_stale_or_changed_authority(self):
        self.to_repair()
        original = copy.deepcopy(self.state['ledger'][-1]['repair_lock'])
        for mutation in ('missing', 'stale', 'outside'):
            with self.subTest(mutation=mutation):
                self.state['ledger'][-1]['repair_lock'] = copy.deepcopy(original)
                if mutation == 'missing':
                    del self.state['ledger'][-1]['repair_lock']
                elif mutation == 'stale':
                    self.state['ledger'][-1]['repair_lock']['handoff_revision'] -= 1
                else:
                    self.state['ledger'][-1]['repair_lock']['scope'] = ['outside.py']
                with self.assertRaises(r.ReviewError):
                    r.advance(self.run, self.state)
                with self.assertRaises(r.ReviewError):
                    self.accept(self.repair_response())
        self.state['ledger'][-1]['repair_lock'] = original
        artifact_path = self.run/'artifacts/revision-002.json'
        artifact = r.read_json(artifact_path)
        artifact['repair_lock']['scope'] = ['outside.py']
        artifact_path.write_text(r.dumps(artifact))
        with self.assertRaisesRegex(r.ReviewError, 'saved adjudication artifact'):
            r.advance(self.run, self.state)
        with self.assertRaisesRegex(r.ReviewError, 'saved adjudication artifact'):
            self.accept(self.repair_response())


    def test_unknown_implementation_response_versions_fail_closed(self):
        for version in (None, 1, 3, '2', 2.0, True):
            with self.subTest(version=version):
                self.state['implementation_response_version'] = version
                for operation in (lambda: r.status_payload(self.run, self.state),
                                  lambda: r.packet(self.state), lambda: r.provider_schema(self.state)):
                    with self.assertRaisesRegex(r.ReviewError, 'unsupported review protocol'):
                        operation()

    def test_obsolete_run_stops_before_writer_dispatch(self):
        self.to_repair()
        for name, change in (
            ('schema', lambda state: state.update(schema_version=1)),
            ('profile', lambda state: state.pop('agent_profile')),
            ('evidence', lambda state: state.update(implementation_evidence_version=1)),
            ('response', lambda state: state.pop('implementation_response_version')),
            ('stage', lambda state: state.update(stage='respond')),
        ):
            with self.subTest(name=name):
                obsolete = copy.deepcopy(self.state)
                change(obsolete)
                r.save(self.run, obsolete)
                original = (self.run/'state.json').read_bytes()
                with patch.object(sys, 'argv', ['review_cli.py', 'step', str(self.run)]), \
                        patch.object(sys, 'stderr', new_callable=io.StringIO) as errors, \
                        patch.object(r, 'execute_process') as execute, \
                        self.assertRaises(SystemExit) as stopped:
                    r.main()
                self.assertEqual(stopped.exception.code, 2)
                self.assertIn('start a new run', errors.getvalue())
                execute.assert_not_called()
                self.assertEqual((self.run/'state.json').read_bytes(), original)
        r.save(self.run, self.state)

    def test_obsolete_diff_run_rejected(self):
        self.start_diff()
        self.state['implementation_evidence_version'] = 1
        with self.assertRaisesRegex(r.ReviewError, 'start a new run'):
            r.require_current_protocol(self.state)

    def test_pending_decision_locks_only_after_readjudication(self):
        self.accept(self.response([finding()]))
        pending = self.response()
        pending['findings'][0].update(disposition='PENDING_USER', rationale='User must choose the behavior.')
        self.accept(pending)
        self.assertEqual(self.state['status'], 'needs_user')
        self.assertNotIn('repair_lock', self.state['ledger'][-1])
        self.state.update(status='ready', stage='adjudicate')
        self.state['handoff_revision'] += 1
        decided = self.response()
        decided['findings'][0].update(disposition='ACCEPTED', rationale='User authorized the scoped correction.')
        self.accept(decided)
        self.assertEqual(self.state['stage'], 'repair')
        self.assertEqual(self.state['ledger'][-1]['repair_lock']['handoff_revision'],
                         self.state['handoff_revision'])

    def test_new_recheck_finding_ends_unresolved_without_second_repair(self):
        self.to_repair()
        p = self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(self.repair_response())
        checked = self.response()
        checked['findings'][0].update(verification_status='PASSED',
                                      verification_evidence=['CHECK-1-1'],
                                      rationale='The corrected average passes its focused test.')
        newly_found = finding()
        newly_found.update(id='FIND-002', location='test_calculator.py:4',
                           evidence='A separate in-scope gap is visible at recheck.')
        checked['findings'].append(newly_found)
        self.accept(checked)
        self.assertEqual(self.state['status'], 'unresolved')
        self.assertEqual([entry['stage'] for entry in self.state['ledger']],
                         ['review', 'adjudicate', 'repair', 'recheck'])

    def test_check_only_failure_recovers_finalization_without_repair(self):
        marker = self.root/'check-ready'
        self.state['check_commands'] = [[
            sys.executable, '-c',
            f'import pathlib,sys; sys.exit(0 if pathlib.Path({str(marker)!r}).exists() else 1)',
        ]]
        self.to_repair()
        p = self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(self.repair_response())
        checked = self.response()
        checked['findings'][0].update(verification_status='PASSED',
                                      verification_evidence=['SOURCE:calculator.py'],
                                      rationale='The scoped source uses the actual value count.')
        self.accept(checked)
        self.assertEqual((self.state['stage'], self.state['status']), ('finalize', 'unresolved'))
        marker.write_text('ready')
        r.rerun_checks(self.run, self.state)
        self.assertEqual((self.state['stage'], self.state['status']), ('finalize', 'ready'))
        self.accept(self.response())
        self.assertEqual(self.state['status'], 'complete')

    def test_check_rerun_keeps_cited_receipt_for_finalization(self):
        marker = self.root/'check-ready'
        self.state['check_commands'] = [
            [sys.executable, '-c', 'pass'],
            [sys.executable, '-c',
             f'import pathlib,sys; sys.exit(0 if pathlib.Path({str(marker)!r}).exists() else 1)'],
        ]
        self.to_repair()
        p = self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(self.repair_response())
        self.assertEqual([check['exit_code'] for check in self.state['checks']], [0, 1])
        checked = self.response()
        checked['findings'][0].update(verification_status='PASSED',
                                      verification_evidence=['CHECK-1-1'],
                                      rationale='The passing focused check covers the corrected average.')
        self.accept(checked)
        self.assertEqual((self.state['stage'], self.state['status']), ('finalize', 'unresolved'))
        reviewed_findings = copy.deepcopy(self.state['findings'])
        with self.assertRaisesRegex(r.ReviewError, 'all configured checks passing'):
            r.validate_response(self.state, self.response())

        r.rerun_checks(self.run, self.state)
        self.assertEqual(self.state['status'], 'unresolved')
        self.assertFalse(r.checks_pass(self.state))
        marker.write_text('ready')
        r.rerun_checks(self.run, self.state)
        self.assertEqual((self.state['stage'], self.state['status']), ('finalize', 'ready'))
        self.state = r.read_json(self.run/'state.json')
        self.assertEqual(self.state['findings'], reviewed_findings)
        self.assertIn('CHECK-1-1', r.evidence_catalog(self.state))
        stale = copy.deepcopy(self.state['cited_check_receipts']['CHECK-1-1'])
        stale.update(id='CHECK-stale', target_fingerprint='0'*64)
        self.state['cited_check_receipts']['CHECK-stale'] = stale
        self.assertNotIn('CHECK-stale', r.evidence_catalog(self.state))
        invalid = self.response()
        invalid['findings'][0]['verification_evidence'] = ['CHECK-stale']
        with self.assertRaisesRegex(r.ReviewError, 'unavailable or stale'):
            r.validate_response(self.state, invalid)
        self.accept(self.response())
        self.assertEqual(self.state['status'], 'complete')
        self.assertEqual(self.state['findings'], reviewed_findings)
        self.assertEqual([entry['stage'] for entry in self.state['ledger'] if entry['stage'] == 'repair'],
                         ['repair'])



    def test_missing_findings_and_invented_evidence_rejected(self):
        self.state['findings']=[finding()]; self.state['stage']='recheck'
        with self.assertRaises(r.ReviewError): r.validate_response(self.state,self.response([]))
        data=self.response(); data['findings'][0].update(disposition='ACCEPTED',rationale='Claim', verification_status='PASSED',verification_evidence=['invented'])
        with self.assertRaises(r.ReviewError): r.validate_response(self.state,data)

    def test_closed_dispositions_cannot_be_overridden_by_repair(self):
        self.to_repair()
        data=self.response(); data['findings'][0].update(disposition='REJECTED',rationale='Changed mind')
        with self.assertRaises(r.ReviewError): r.validate_response(self.state,data)


    def test_only_recheck_can_change_implementation_verification(self):
        self.accept(self.response([finding()]))
        coordinator = self.response()
        coordinator['findings'][0].update(
            disposition='ACCEPTED', rationale='Adjudication cannot set verification.',
            verification_status='FAILED',
        )
        with self.assertRaisesRegex(r.ReviewError, 'Only independent recheck'):
            r.validate_response(self.state, coordinator)

    def test_recheck_preserves_dispositions_and_allows_new_findings(self):
        accepted=finding(); accepted.update(disposition='ACCEPTED',rationale='Adjudicated defect.')
        self.state.update(stage='recheck',findings=[accepted])
        data=self.response()
        data['findings'][0].update(disposition='REJECTED',rationale='Changed mind at recheck.')
        with self.assertRaises(r.ReviewError): r.validate_response(self.state,data)
        new=finding(); new.update(id='FIND-002')
        data=self.response([accepted,new])
        r.validate_response(self.state,data)

    def test_false_positive_retained(self):
        self.use_passing_check()
        self.accept(self.response([finding()]))
        data=self.response(); data['findings'][0].update(disposition='REJECTED',rationale='Coordinator rejects the unsupported finding.')
        self.accept(data)
        self.assertEqual(self.state['stage'],'finalize')
        self.accept(self.response())
        self.assertEqual(self.state['findings'][0]['disposition'],'REJECTED')
        self.assertEqual([entry['stage'] for entry in self.state['ledger']],
                         ['review', 'adjudicate', 'finalize'])

    def test_default_profile_is_frozen_into_new_runs(self):
        expected = {
            'reviewer': {'model': 'claude-opus-5-6', 'effort': 'high'},
            'coordinator': {'model': 'gpt-6.3-astra', 'effort': 'xhigh'},
            'implementer': {'model': 'gpt-6.2-sol', 'effort': 'xhigh'},
        }
        self.assertEqual(self.state['schema_version'], 2)
        self.assertEqual(self.state['implementation_evidence_version'], 2)
        self.assertEqual(self.state['agent_profile'], expected)
        self.assertEqual(r.read_json(self.run/'state.json')['agent_profile'], expected)
        original = r.read_json(self.run/'original.json')
        self.assertEqual(original['agent_profile'], expected)
        for stage in ('review', 'recheck'):
            self.state['stage'] = stage
            argv = r.cli_argv(self.state, self.run)
            self.assertEqual(argv[argv.index('--model') + 1], 'claude-opus-5-6')
            self.assertEqual(argv[argv.index('--effort') + 1], 'high')

    def test_plan_default_profile_adds_researcher(self):
        args = copy.deepcopy(self.args)
        args.mode = 'plan'
        args.plan = str(ROOT/'tests/fixtures/sound-plan.md')
        run, state = r.initialize(args)
        expected = {
            'reviewer': {'model': 'claude-opus-5-6', 'effort': 'high'},
            'coordinator': {'model': 'gpt-6.3-astra', 'effort': 'xhigh'},
            'researcher': {'model': 'gpt-6.3-astra', 'effort': 'high'},
        }
        self.assertEqual(state['agent_profile'], expected)
        self.assertEqual(r.read_json(run/'original.json')['agent_profile'], expected)
        self.start_diff()
        del expected['researcher']
        self.assertEqual(self.state['agent_profile'], expected)

    def test_implementer_commands_use_frozen_new_default(self):
        self.to_repair()
        with patch.dict(r.DEFAULT_PROFILES['review-implementation']['implementer'],
                        {'model': 'gpt-future-default', 'effort': 'low'}), patch.object(
                            r, 'load_runtime_config', side_effect=AssertionError('Must use frozen profile')):
            for session in (None, '11111111-1111-4111-8111-111111111111'):
                with self.subTest(session=session):
                    state = r.read_json(self.run/'state.json')
                    state['sessions']['sol'] = session
                    r.save(self.run, state)
                    argv = r.cli_argv(r.read_json(self.run/'state.json'), self.run)
                    self.assertEqual(argv[argv.index('--model')+1], 'gpt-6.2-sol')
                    self.assertIn('model_reasoning_effort="xhigh"', argv)
                    self.assertIn('sandbox_mode="workspace-write"', argv)
                    self.assertIn('sandbox_workspace_write.network_access=false', argv)
                    self.assertEqual('resume' in argv, session is not None)
                    if session:
                        self.assertEqual(argv[-2:], [session, '-'])

    def test_reviewer_selection_and_profile_precedence(self):
        cases = [
            ({}, ['--reviewer-provider', 'codex'], 'codex', 'gpt-6.3-astra', 'high'),
            ({'effort': 'ultra'}, ['--reviewer-provider', 'codex'], 'codex', 'gpt-6.3-astra', 'ultra'),
            ({'provider': 'codex'}, [], 'codex', 'gpt-6.3-astra', 'high'),
            ({'provider': 'codex', 'model': 'alias', 'effort': 'minimal'},
             ['--reviewer-model', 'gpt-override', '--reviewer-effort', 'ultra'], 'codex', 'gpt-override', 'ultra'),
            ({'model': 'alias'}, [], 'claude', 'alias', 'high'),
            ({'provider': 'claude', 'model': 'alias'}, ['--reviewer-provider', 'codex'], 'codex', 'alias', 'high'),
        ]
        parser = r.build_parser()
        for mode in ('diff', 'implementation'):
            for configured, flags, provider, model, effort in cases:
                with self.subTest(mode=mode, configured=configured, flags=flags):
                    args = parser.parse_args([
                        'start', mode, '--project', self.args.project, '--requirements', self.args.requirements,
                        '--base', self.args.base, '--scope', 'calculator.py', '--scope', 'test_calculator.py',
                        '--check', self.args.check[0], '--runs-dir', self.args.runs_dir, *flags,
                    ])
                    r.RUNTIME_CONFIG.write_text(r.dumps({'skills': {r.MODE_TO_SKILL[mode]: {
                        'reviewer': configured}}}))
                    run, state = r.initialize(args)
                    for stage in (('review', 'recheck') if mode == 'implementation' else ('review',)):
                        state['stage'] = stage
                        self.assertEqual(r.agent_candidate(state, 'opus'),
                                         {'provider': provider, 'model': model, 'effort': effort})
                        if provider == 'codex':
                            self.assertIn('sandbox_mode="read-only"', r.cli_argv(state, run))

    def test_reviewer_conflicts_and_reachable_claude_reject_before_artifacts(self):
        args = copy.deepcopy(self.args)
        args.runs_dir = str(self.root / 'invalid-runs')
        args.reviewer_provider = 'codex'
        for reviewer, flags, error in [
            ({'model': 'claude-custom'}, {}, 'requires provider'),
            ({'provider': 'invalid'}, {}, 'provider'),
            ({'fallbacks': [{'provider': 'claude', 'model': 'gpt-custom', 'effort': 'high'}]}, {}, 'requires provider'),
            ({}, {'reviewer_provider': 'claude', 'reviewer_effort': 'ultra'}, 'effort'),
            ({}, {'implementer_model': 'claude-writer'}, 'Cannot locate executable'),
            ({'fallbacks': [{'provider': 'claude', 'model': 'alias', 'effort': 'high'}]}, {}, 'Cannot locate executable'),
        ]:
            with self.subTest(reviewer=reviewer, flags=flags):
                current = copy.deepcopy(args)
                for field, value in flags.items():
                    setattr(current, field, value)
                r.RUNTIME_CONFIG.write_text(r.dumps({'skills': {'review-implementation': {'reviewer': reviewer}}}))
                with patch.dict(os.environ, {'AGENT_REVIEW_CLAUDE_BIN': '/missing/claude'}), \
                        self.assertRaisesRegex(r.ReviewError, error):
                    r.initialize(current)
                self.assertFalse(Path(current.runs_dir).exists())

    def test_historical_mismatched_reviewer_keeps_frozen_route(self):
        self.state['agent_profile']['reviewer']['model'] = 'gpt-historical'
        self.state['agent_fallbacks']['reviewer'] = [{'provider': 'claude', 'model': 'gpt-old', 'effort': 'high'}]
        for has_snapshot in (True, False):
            if not has_snapshot:
                del self.state['agent_providers']
            r.save(self.run, self.state)
            r.RUNTIME_CONFIG.write_text(r.dumps({'skills': {'review-implementation': {'reviewer': {'provider': 'codex'}}}}))
            with patch.object(sys, 'argv', ['review_cli.py', 'status', str(self.run)]), \
                    patch('sys.stdout', new_callable=io.StringIO) as output:
                r.main()
            status = json.loads(output.getvalue())
            self.assertEqual(status['agent_providers']['reviewer'], 'claude')
            self.assertEqual(status['agent_profile']['reviewer']['model'], 'gpt-historical')
            self.assertIn('gpt-historical', r.cli_argv(self.state, self.run))

    def test_fable_override_is_frozen_for_independent_claude_stages(self):
        args = copy.deepcopy(self.args)
        args.reviewer_model = 'claude-fable-5-2'
        args.reviewer_effort = 'high'
        run, state = r.initialize(args)
        self.assertEqual(r.read_json(run / 'original.json')['agent_profile']['reviewer'],
                         {'model': 'claude-fable-5-2', 'effort': 'high'})
        for stage in ('review', 'recheck'):
            with self.subTest(stage=stage):
                state['stage'] = stage
                self.assertEqual(r.agent_provider(state, 'opus'), 'claude')
                argv = r.cli_argv(state, run)
                self.assertEqual(argv[argv.index('--model') + 1], 'claude-fable-5-2')
                self.assertEqual(argv[argv.index('--effort') + 1], 'high')
                self.assertEqual(argv[argv.index('--tools') + 1], 'Read,Glob,Grep')
                self.assertEqual(argv[argv.index('--permission-mode') + 1], 'plan')

    def test_claude_writer_permissions_and_independent_session(self):
        args = copy.deepcopy(self.args)
        args.implementer_model = 'claude-opus-5-5'
        args.implementer_effort = 'high'
        self.run, self.state = r.initialize(args)
        self.to_repair()
        reviewer_session = '11111111-1111-4111-8111-111111111111'
        self.state['sessions']['opus'] = reviewer_session
        self.state['scope'].append('src/[id]/space name*.py')
        argv = r.cli_argv(self.state, self.run)
        self.assertNotIn('--resume', argv)
        self.assertEqual(argv[argv.index('--tools') + 1], 'Read,Glob,Grep,Edit,Write')
        self.assertEqual(argv[argv.index('--allowedTools') + 1], 'Read,Glob,Grep')
        self.assertEqual(argv[argv.index('--permission-mode') + 1], 'manual')
        self.assertEqual(argv[argv.index('--permission-prompts') + 1], 'none')
        self.assertEqual(argv[argv.index('--add-dir') + 1], str(self.project))
        settings = json.loads(argv[argv.index('--settings') + 1])
        self.assertTrue(settings['disableAllHooks'])
        self.assertEqual(settings['permissions']['allow'], [
            f'Edit(/{self.project}/calculator.py)', f'Edit(/{self.project}/test_calculator.py)',
            f'Edit(/{self.project}/src/\\[id\\]/space\\ name\\*.py)'])
        for flag in ('--safe-mode', '--restricted', '--strict-mcp-config', '--no-chrome'):
            self.assertIn(flag, argv)
        call = self.root / 'claude-writer'
        call.mkdir()
        r.write_new(call / 'stdout.log', {'structured_output': self.repair_response(),
                    'session_id': reviewer_session, 'modelUsage': {'claude-opus-5-5': {}}})
        with self.assertRaisesRegex(r.ReviewError, 'reused a previous session'):
            r.extract_response(self.state, call)
        for stage in ('review', 'recheck'):
            self.state['stage'] = stage
            argv = r.cli_argv(self.state, self.run)
            self.assertEqual(argv[argv.index('--tools') + 1], 'Read,Glob,Grep')
            self.assertEqual(argv[argv.index('--permission-mode') + 1], 'plan')
            self.assertNotIn('permissions', json.loads(argv[argv.index('--settings') + 1]))

    def test_repair_check_instructions_follow_writer_provider(self):
        args = copy.deepcopy(self.args)
        args.implementer_model = 'claude-opus-5-5'
        args.implementer_effort = 'high'
        self.run, self.state = r.initialize(args)
        self.to_repair()
        def header(state):
            text = r.prompt(state)
            self.assertIn(r.dumps(r.packet(state)), text)
            return text.split('\nCURRENT HANDOFF\n')[0]
        claude = header(self.state)
        self.assertNotIn('Run relevant local checks', claude)
        self.assertNotIn('Describe work and check results', claude)
        self.assertIn('The helper runs the locked checks after this repair', claude)
        self.assertIn('do not claim check results you did not observe', claude)
        self.state['agent_profile']['implementer'] = {'model': 'gpt-6.1-sol', 'effort': 'xhigh'}
        self.state['agent_providers']['implementer'] = 'codex'
        explicit = header(self.state)
        del self.state['agent_providers']
        for codex in (explicit, header(self.state)):
            self.assertIn('Run relevant local checks.', codex)
            self.assertIn('Describe work and check results in summary or rationale.', codex)
            self.assertNotIn('The helper runs the locked checks', codex)

    def test_writer_provider_snapshot_and_legacy_routing(self):
        for view in (self.state, r.read_json(self.run / 'original.json'),
                     r.packet(self.state), r.status_payload(self.run, self.state)):
            self.assertEqual(view['agent_providers']['implementer'], 'codex')
        self.assertIn('Implementer (Codex): gpt-6.2-sol (xhigh)', (self.run / 'handoff.md').read_text())
        self.state['agent_profile']['implementer'] = {'model': 'gpt-6.1-sol', 'effort': 'xhigh'}
        del self.state['agent_providers']
        self.state['stage'] = 'repair'
        self.assertEqual(r.agent_provider(self.state), 'codex')
        self.assertIn('sandbox_mode="workspace-write"', r.cli_argv(self.state, self.run))
        for providers in (None, {}, {'implementer': 'unknown'}, {**r.ROLE_PROVIDERS, 'reviewer': 'codex'}):
            self.state['agent_providers'] = providers
            with self.assertRaises(r.ReviewError):
                r.agent_candidate(self.state, 'sol')

    def test_claude_writer_rejects_effort_before_artifacts(self):
        args = copy.deepcopy(self.args)
        args.implementer_model = 'claude-opus-5-5'
        args.implementer_effort = 'ultra'
        before = set((self.root / 'runs').iterdir())
        with self.assertRaisesRegex(r.ReviewError, 'effort must be one of'):
            r.initialize(args)
        self.assertEqual(set((self.root / 'runs').iterdir()), before)

    def test_claude_writer_auth_and_host_reviewer_guard(self):
        args = copy.deepcopy(self.args)
        args.implementer_model = 'claude-opus-5-5'
        args.implementer_effort = 'high'
        self.run, self.state = r.initialize(args)
        self.use_passing_check()
        self.to_repair()
        command = r.command
        def logged_out(argv, *args, **kwargs):
            return (subprocess.CompletedProcess(argv, 1, '', '') if argv[1:3] == ['auth', 'status']
                    else command(argv, *args, **kwargs))
        with patch.object(r, 'execute_process') as execute, patch.object(r, 'command', side_effect=logged_out):
            with self.assertRaisesRegex(r.ReviewError, 'cannot launch a writer'):
                r.advance(self.run, self.state)
            self.assertEqual(self.state['status'], 'ready')
            self.assertEqual(list((self.run / 'calls').iterdir()), [])
            with self.assertRaisesRegex(r.ReviewError, 'Reviewer-only launch'):
                r.advance(self.run, self.state, reviewer_only=True)
        execute.assert_not_called()

    def test_version_two_sol_six_runs_keep_frozen_implementer(self):
        with patch.dict(r.DEFAULT_PROFILES['review-implementation']['implementer'],
                        {'model': 'gpt-6-sol', 'effort': 'xhigh'}):
            run, state = r.initialize(copy.deepcopy(self.args))
        state['schema_version'] = 2
        r.save(run, state)
        self.assertEqual(state['schema_version'], 2)
        self.assertEqual(r.DEFAULT_PROFILES['review-implementation']['implementer']['model'], 'gpt-6.2-sol')
        original_bytes = (run/'original.json').read_bytes()
        for session in (None, '11111111-1111-4111-8111-111111111111'):
            with self.subTest(session=session):
                state['stage'] = 'repair'
                state['sessions']['sol'] = session
                r.save(run, state)
                saved_bytes = (run/'state.json').read_bytes()
                loaded = r.read_json(run/'state.json')
                self.assertEqual(loaded['agent_profile']['implementer'],
                                 {'model': 'gpt-6-sol', 'effort': 'xhigh'})
                argv = r.cli_argv(loaded, run)
                self.assertEqual(argv[argv.index('--model')+1], 'gpt-6-sol')
                self.assertIn('model_reasoning_effort="xhigh"', argv)
                self.assertEqual('resume' in argv, session is not None)
                if session:
                    self.assertEqual(argv[-2:], [session, '-'])
                self.assertEqual((run/'state.json').read_bytes(), saved_bytes)
                self.assertEqual((run/'original.json').read_bytes(), original_bytes)

    def test_explicit_sol_six_implementer_overrides_retain_precedence(self):
        config_path = self.root/'runtime.local.json'
        for configured, override, expected in (
            ({'model': 'gpt-6-sol'}, {}, {'model': 'gpt-6-sol', 'effort': 'xhigh'}),
            ({'model': 'gpt-6.1-sol', 'effort': 'high'}, {'model': 'gpt-6-sol'},
             {'model': 'gpt-6-sol', 'effort': 'high'}),
            ({'model': 'gpt-6.1-sol', 'effort': 'high'}, {'model': 'gpt-6-sol', 'effort': 'xhigh'},
             {'model': 'gpt-6-sol', 'effort': 'xhigh'}),
        ):
            with self.subTest(configured=configured, override=override):
                config_path.write_text(json.dumps({'skills': {'review-implementation': {
                    'implementer': configured,
                }}}))
                args = copy.deepcopy(self.args)
                for field, value in override.items():
                    setattr(args, f'implementer_{field}', value)
                run, state = r.initialize(args)
                self.assertEqual(state['agent_profile']['implementer'], expected)
                self.assertEqual(r.read_json(run/'original.json')['agent_profile']['implementer'], expected)

    def test_per_skill_config_and_run_overrides_resolve_independently(self):
        config_path = self.root/'runtime.local.json'
        config_path.write_text(json.dumps({'skills': {
            'review-plan': {
                'reviewer': {'model': 'claude-plan-reviewer', 'effort': 'medium'},
                'coordinator': {'model': 'gpt-plan-coordinator', 'effort': 'high'},
            },
            'review-implementation': {
                'reviewer': {'model': 'claude-implementation-reviewer', 'effort': 'xhigh'},
                'coordinator': {'model': 'gpt-implementation-coordinator', 'effort': 'ultra'},
                'implementer': {'model': 'gpt-implementation-writer', 'effort': 'low'},
            },
        }}))
        plan_args = copy.deepcopy(self.args)
        plan_args.mode = 'plan'
        plan_args.plan = str(ROOT/'tests/fixtures/sound-plan.md')
        plan_args.coordinator_model = 'gpt-run-override'
        plan_args.coordinator_effort = 'max'
        implementation_args = copy.deepcopy(self.args)
        implementation_args.implementer_effort = 'medium'
        with patch.object(r, 'RUNTIME_CONFIG', config_path):
            _, plan_state = r.initialize(plan_args)
            _, implementation_state = r.initialize(implementation_args)
        self.assertEqual(plan_state['agent_profile'], {
            'reviewer': {'model': 'claude-plan-reviewer', 'effort': 'medium'},
            'coordinator': {'model': 'gpt-run-override', 'effort': 'max'},
            'researcher': {'model': 'gpt-6.3-astra', 'effort': 'high'},
        })
        self.assertEqual(implementation_state['agent_profile']['reviewer']['model'],
                         'claude-implementation-reviewer')
        self.assertEqual(implementation_state['agent_profile']['coordinator']['effort'], 'ultra')
        self.assertEqual(implementation_state['agent_profile']['implementer'],
                         {'model': 'gpt-implementation-writer', 'effort': 'medium'})

    def test_run_profile_does_not_drift_with_runtime_config(self):
        config_path = self.root/'runtime.local.json'
        config_path.write_text(json.dumps({'skills': {'review-implementation': {
            'reviewer': {'model': 'claude-opus-5-5', 'effort': 'high'},
            'coordinator': {'model': 'gpt-frozen', 'effort': 'high'},
        }}}))
        with patch.object(r, 'RUNTIME_CONFIG', config_path):
            run, state = r.initialize(copy.deepcopy(self.args))
        config_path.write_text(json.dumps({'skills': {'review-implementation': {
            'coordinator': {'model': 'gpt-changed', 'effort': 'max'},
        }}}))
        state['stage'] = 'adjudicate'
        self.assertEqual(r.agent_settings(state, 'astra'), ('gpt-frozen', 'high'))
        self.assertIn('gpt-frozen', r.cli_argv(state, run))
        config_path.unlink()
        self.assertEqual(r.agent_settings(state, 'astra'), ('gpt-frozen', 'high'))
        saved = r.read_json(run/'state.json')
        saved['stage'] = 'recheck'
        self.assertEqual(r.agent_settings(saved, 'opus'), ('claude-opus-5-5', 'high'))
        self.assertIn('claude-opus-5-5', r.cli_argv(saved, run))

    def test_malformed_runtime_profiles_fail_before_run_creation(self):
        cases = [
            '{',
            json.dumps({'unexpected': True}),
            json.dumps({'skills': {'unknown-skill': {}}}),
            json.dumps({'skills': {'review-plan': {'implementer': {}}}}),
            json.dumps({'skills': {'review-plan': {'reviewer': {'temperature': 'hot'}}}}),
            json.dumps({'skills': {'review-plan': {'reviewer': {'model': '   '}}}}),
            json.dumps({'skills': {'review-plan': {'reviewer': {'effort': 'ultra'}}}}),
        ]
        for index, content in enumerate(cases):
            with self.subTest(content=content):
                config_path = self.root/f'invalid-{index}.json'
                config_path.write_text(content)
                args = copy.deepcopy(self.args)
                args.runs_dir = str(self.root/f'invalid-runs-{index}')
                with patch.object(r, 'RUNTIME_CONFIG', config_path), self.assertRaises(r.ReviewError):
                    r.initialize(args)
                self.assertFalse(Path(args.runs_dir).exists())

    def test_plan_rejects_implementer_override_before_run_creation(self):
        config_path = self.root/'empty-runtime.json'
        config_path.write_text('{}')
        args = copy.deepcopy(self.args)
        args.mode = 'plan'
        args.plan = str(ROOT/'tests/fixtures/sound-plan.md')
        args.implementer_model = 'gpt-6-sol'
        args.runs_dir = str(self.root/'invalid-plan-runs')
        with patch.object(r, 'RUNTIME_CONFIG', config_path), self.assertRaisesRegex(
                r.ReviewError, 'do not have an implementer'):
            r.initialize(args)
        self.assertFalse(Path(args.runs_dir).exists())


    def test_model_settings_on_resume(self):
        self.state['agent_providers']['implementer'] = 'codex'
        self.state['agent_profile'] = {
            'reviewer': {'model': 'claude-custom-reviewer', 'effort': 'medium'},
            'coordinator': {'model': 'gpt-custom-coordinator', 'effort': 'high'},
            'implementer': {'model': 'gpt-custom-implementer', 'effort': 'max'},
        }
        for who,stage in [('opus','review'),('astra','adjudicate'),('sol','repair')]:
            self.state['stage']=stage; self.state['sessions'][who]='11111111-1111-4111-8111-111111111111'
            argv=r.cli_argv(self.state,self.run)
            model, effort = r.agent_settings(self.state, who)
            self.assertIn(model,argv)
            self.assertNotIn('--last',argv)
            if who=='opus':
                self.assertNotIn('--resume', argv)
                self.assertIn('--safe-mode',argv); self.assertIn('Read,Glob,Grep',argv)
                self.assertIn('--restricted',argv); self.assertIn('mcp__*',argv)
                self.assertEqual(argv[argv.index('--effort')+1],effort)
            else:
                self.assertEqual('resume' in argv, who == 'sol')
                self.assertIn(f'model_reasoning_effort="{effort}"',argv)
                self.assertIn('sandbox_mode="'+('workspace-write' if who=='sol' else 'read-only')+'"',argv)
                if who=='sol': self.assertIn('sandbox_workspace_write.writable_roots='+json.dumps([str(self.project)]),argv)

    def test_fresh_and_historical_resumed_response_identity(self):
        old = '11111111-1111-4111-8111-111111111111'
        fresh = '22222222-2222-4222-8222-222222222222'
        self.state['sessions']['opus'] = old
        call = self.root/'identity-call'
        call.mkdir()
        def output(session):
            (call/'stdout.log').write_text(json.dumps({'structured_output': self.response([]),
                'session_id': session, 'modelUsage': {self.state['agent_profile']['reviewer']['model']: {}}}))
        for session in (None, old, 'invalid'):
            output(session)
            with self.assertRaises(r.ReviewError):
                r.extract_response(self.state, call)
        output(fresh)
        self.assertEqual(r.extract_response(self.state, call)[1], fresh)
        r.write_new(call/'invocation.json', {'argv': ['claude', '--resume', old]})
        with self.assertRaisesRegex(r.ReviewError, 'different session'):
            r.extract_response(self.state, call)
        output(old)
        self.assertEqual(r.extract_response(self.state, call)[1], old)

    def test_claude_auth_status_uses_frozen_binary(self):
        self.state['claude_binary'] = '/pinned/claude'
        responses = (
            (0, '{"loggedIn": true, "email": "private@example.invalid"}', None),
            (1, '{"loggedIn": false}', 'unavailable in this execution context'),
            (0, '{"loggedIn": false}', 'did not confirm a login'),
            (0, 'not JSON', 'invalid JSON'),
            (2, '', 'could not be checked'),
        )
        for code, output, error in responses:
            with self.subTest(code=code, output=output), patch.object(
                    r, 'command', return_value=subprocess.CompletedProcess([], code, output, '')) as run:
                if error:
                    with self.assertRaisesRegex(r.ReviewError, error) as caught:
                        r.assert_claude_auth(self.state)
                    self.assertNotIn('private@example.invalid', str(caught.exception))
                else:
                    r.assert_claude_auth(self.state)
                run.assert_called_once_with(['/pinned/claude', 'auth', 'status', '--json'], self.project)

    def test_hidden_claude_login_keeps_review_ready_after_sandboxed_checks(self):
        with patch.object(r, 'assert_claude_auth', side_effect=r.ReviewError('auth context unavailable')), \
                patch.object(r, 'cli_argv') as reviewer_command:
            with self.assertRaisesRegex(r.ReviewError, 'auth context unavailable'):
                r.advance(self.run, self.state)
        reviewer_command.assert_not_called()
        self.assertEqual((self.state['stage'], self.state['status']), ('review', 'ready'))
        self.assertEqual(len(self.state['checks']), 1)
        self.assertEqual((self.state['sessions'], self.state['ledger']), ({}, []))
        self.assertEqual(list((self.run/'calls').iterdir()), [])
        self.assertNotIn('last_call', self.state)
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'ready')

    def test_reviewer_only_step_rejects_codex_and_unprepared_checks(self):
        for stage in ('adjudicate', 'repair', 'review'):
            with self.subTest(stage=stage):
                self.state['stage'] = stage
                r.save(self.run, self.state)
                before = (self.run/'state.json').read_bytes()
                with patch.object(sys, 'argv', ['review_cli.py', 'step', str(self.run), '--reviewer-only']), \
                        patch('sys.stdout', new_callable=io.StringIO), \
                        patch('sys.stderr', new_callable=io.StringIO) as stderr, \
                        patch.object(r, 'advance') as advance:
                    with self.assertRaises(SystemExit) as stopped:
                        r.main()
                self.assertEqual(stopped.exception.code, 2)
                self.assertIn('Reviewer-only step requires', stderr.getvalue())
                advance.assert_not_called()
                self.assertEqual((self.run/'state.json').read_bytes(), before)
                self.assertEqual(list((self.run/'calls').iterdir()), [])
        self.state['stage'] = 'review'
        self.use_passing_check()
        self.state['checks'][0]['target_fingerprint'] = 'stale'
        r.save(self.run, self.state)
        with patch.object(sys, 'argv', ['review_cli.py', 'step', str(self.run), '--reviewer-only']), \
                patch('sys.stdout', new_callable=io.StringIO), \
                patch('sys.stderr', new_callable=io.StringIO) as stderr, \
                patch.object(r, 'advance') as advance:
            with self.assertRaises(SystemExit) as stopped:
                r.main()
        self.assertEqual(stopped.exception.code, 2)
        self.assertIn('current check receipts', stderr.getvalue())
        advance.assert_not_called()

    def test_reviewer_only_step_dispatches_one_claude_stage(self):
        args = copy.deepcopy(self.args)
        args.mode = 'plan'
        args.plan = str(ROOT/'tests/fixtures/sound-plan.md')
        run, state = r.initialize(args)
        with patch.object(sys, 'argv', ['review_cli.py', 'step', str(run), '--reviewer-only']), \
                patch('sys.stderr', new_callable=io.StringIO), patch.object(r, 'advance') as advance:
            with self.assertRaises(SystemExit) as stopped:
                r.main()
        self.assertEqual(stopped.exception.code, 2)
        advance.assert_not_called()
        research = r.read_json(ROOT / 'tests/fixtures/research.json')
        research.update({key: state[key] for key in ('run_id', 'stage', 'handoff_revision', 'target_fingerprint')})
        r.accept(run, state, research, {**r.agent_candidate(state, 'researcher'), 'observed': {'source': 'fixture'}})
        with patch.object(sys, 'argv', ['review_cli.py', 'step', str(run), '--reviewer-only']), \
                patch('sys.stdout', new_callable=io.StringIO), patch.object(r, 'advance') as advance:
            r.main()
        advance.assert_called_once()
        self.assertEqual(list((run/'calls').iterdir()), [])
        self.state['check_commands'] = [[sys.executable, '-c', 'raise SystemExit(1)']]
        r.perform_checks(self.run, self.state)
        self.assertEqual(self.state['checks'][0]['exit_code'], 1)
        r.save(self.run, self.state)
        with patch.object(sys, 'argv', ['review_cli.py', 'step', str(self.run), '--reviewer-only']), \
                patch('sys.stdout', new_callable=io.StringIO), patch.object(r, 'advance') as advance:
            r.main()
        advance.assert_called_once()

    def test_plan_cannot_enter_an_implementation_stage(self):
        self.state.update(mode='plan', stage='repair',
                          agent_profile=copy.deepcopy(r.DEFAULT_PROFILES['review-plan']))
        with self.assertRaisesRegex(r.ReviewError, 'unsupported review protocol'):
            r.cli_argv(self.state,self.run)

    def test_profile_is_visible_in_status_packet_receipt_and_handoff(self):
        self.state['agent_profile']['reviewer'] = {
            'model': 'claude-visible-reviewer', 'effort': 'medium'}
        payload = r.status_payload(self.run, self.state)
        self.assertEqual(payload['agent_profile'], self.state['agent_profile'])
        self.assertEqual(r.packet(self.state)['agent_profile'], self.state['agent_profile'])
        self.use_passing_check()
        self.accept(self.response([]))
        self.assertEqual(self.state['ledger'][0]['agent']['model'], 'claude-visible-reviewer')
        handoff = (self.run/'handoff.md').read_text()
        self.assertIn('Reviewer (Claude): claude-visible-reviewer (medium)', handoff)
        self.assertIn('By claude-visible-reviewer (medium)', handoff)

    def test_parser_accepts_per_run_profile_flags(self):
        args = r.build_parser().parse_args([
            'start', 'plan', '--requirements', str(ROOT/'tests/fixtures/requirements.md'),
            '--plan', str(ROOT/'tests/fixtures/sound-plan.md'),
            '--reviewer-model', 'claude-custom', '--reviewer-effort', 'xhigh',
            '--coordinator-model', 'gpt-custom', '--coordinator-effort', 'ultra',
        ])
        self.assertEqual(args.reviewer_model, 'claude-custom')
        self.assertEqual(args.reviewer_effort, 'xhigh')
        self.assertEqual(args.coordinator_model, 'gpt-custom')
        self.assertEqual(args.coordinator_effort, 'ultra')

    def test_paths_and_symlink_execution(self):
        with patch.dict(os.environ,{'CODEX_HOME':str(self.root/'codex')},clear=True), \
                patch.object(Path, 'home', side_effect=RuntimeError('Home lookup unavailable')):
            self.assertEqual(r.runs_root(),self.root/'codex/review-runs')
            with patch.dict(os.environ,{'AGENT_REVIEW_RUNS_DIR':str(self.root/'env')}):
                self.assertEqual(r.runs_root(),self.root/'env')
                self.assertEqual(r.runs_root(str(self.root/'cli')),self.root/'cli')
        link=self.root/'helper.py'; link.symlink_to(ROOT/'scripts/review_cli.py')
        result=subprocess.run([sys.executable,str(link),'--help'],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_single_project_lock(self):
        with r.project_lock(self.project):
            with self.assertRaises(r.ReviewError):
                with r.project_lock(self.project): pass

    def test_unsafe_lock_directories_rejected(self):
        lock_root=self.root/'lock-root'; lock_root.mkdir()
        uid=os.getuid()
        locks=lock_root/f'agent-review-locks-{uid}'
        with patch.object(r,'LOCK_ROOT',lock_root):
            locks.mkdir(mode=0o700)
            locks.chmod(0o770)
            with self.assertRaises(r.ReviewError):
                with r.project_lock(self.project): pass
            locks.chmod(0o700)
            locks.rmdir()
            private=self.root/'private'; private.mkdir(mode=0o700)
            locks.symlink_to(private,target_is_directory=True)
            with self.assertRaises(r.ReviewError):
                with r.project_lock(self.project): pass
            locks.unlink()
            foreign=lock_root/f'agent-review-locks-{uid+1}'
            foreign.mkdir(mode=0o700)
            with patch.object(r.os,'getuid',return_value=uid+1):
                with self.assertRaises(r.ReviewError):
                    with r.project_lock(self.project): pass

    def test_symlinked_lock_file_rejected_without_target_write(self):
        lock_root=self.root/'lock-root'; lock_root.mkdir()
        locks=lock_root/f'agent-review-locks-{os.getuid()}'
        locks.mkdir(mode=0o700)
        target=self.root/'untouched.txt'; target.write_text('keep this content')
        (locks/(r.digest(str(self.project))+'.lock')).symlink_to(target)
        with patch.object(r,'LOCK_ROOT',lock_root):
            with self.assertRaises(r.ReviewError):
                with r.project_lock(self.project): pass
        self.assertEqual(target.read_text(),'keep this content')

    def test_one_repair_pass_limit(self):
        self.to_repair()
        self.state['round'] = 1
        with self.assertRaisesRegex(r.ReviewError, 'one repair pass'):
            r.advance(self.run,self.state)

    def test_check_failure_does_not_complete(self):
        self.to_repair(); self.accept(self.repair_response())
        self.assertNotEqual(self.state['checks'][0]['exit_code'],0)
        data=self.response(); data['findings'][0].update(verification_status='FAILED',rationale='Acceptance test still fails.')
        self.accept(data)
        self.assertEqual(self.state['stage'],'recheck')
        self.assertEqual(self.state['status'],'unresolved')
        self.assertEqual(self.state['ledger'][-1]['stage'], 'recheck')


    def test_external_coordinator_yield(self):
        self.use_passing_check()
        self.state['stage']='adjudicate'
        self.state['agent_profile']['coordinator'] = {'model': 'gpt-6-luna', 'effort': 'high'}
        r.advance(self.run,self.state,external_coordinator=True)
        self.assertEqual(self.state['status'],'awaiting_coordinator')
        request=r.read_json(self.run/'external-request.json')
        self.assertEqual(request['required_model'],'gpt-6-luna')
        self.assertEqual(request['required_effort'],'high')
        self.assertIn(r.dumps(request['packet']), request['prompt'])
        self.assertEqual(request['schema'], r.provider_schema(self.state))
        self.assertEqual(request['packet']['run_id'],self.state['run_id'])

    def test_external_submission_must_match_frozen_profile(self):
        self.state['agent_profile']['coordinator'] = {'model': 'gpt-6-luna', 'effort': 'high'}
        with self.assertRaisesRegex(r.ReviewError, 'exactly match'):
            r.external_submission_config(self.state, 'gpt-6-astra', 'max')
        config = r.external_submission_config(self.state, 'gpt-6-luna', 'high')
        self.assertEqual(config['model'], 'gpt-6-luna')
        self.assertEqual(config['effort'], 'high')


    def test_step_dispatches_one_stage_with_frozen_profile(self):
        for mode in ('plan', 'implementation'):
            with self.subTest(mode=mode):
                args = copy.deepcopy(self.args)
                args.mode = mode
                args.plan = str(ROOT/'tests/fixtures/sound-plan.md') if mode == 'plan' else None
                self.run, self.state = r.initialize(args)
                if mode == 'plan':
                    self.state.update(schema_version=2, stage='review')
                    self.state['agent_profile'].pop('researcher')
                    self.state['agent_fallbacks'].pop('researcher')
                    self.state.pop('agent_providers')
                    self.state['target_fingerprint'] = r.digest(r.target(self.state))
                self.state['agent_profile']['reviewer'] = {'model': 'fixture-reviewer', 'effort': 'low'}
                if mode == 'implementation':
                    self.use_passing_check()
                r.save(self.run, self.state)
                response = self.response([finding()])
                if mode == 'plan':
                    response.pop('findings')
                    response.pop('plan_markdown')
                    response.update(plan_protocol_version=2, new_findings=[
                        {key: finding()[key] for key in r.FINDING_DEFINITION_FIELDS}])
                config = {'model': 'fixture-reviewer', 'effort': 'low', 'observed': {'source': 'fixture'}}
                with patch.object(sys, 'argv', ['review_cli.py', 'step', str(self.run)]), \
                        patch.object(sys, 'stdout', new_callable=io.StringIO) as output, \
                        patch.object(r, 'assert_claude_auth'), \
                        patch.object(r, 'execute_process') as execute, \
                        patch.object(r, 'extract_response', return_value=(response, None, config)):
                    r.main()
                execute.assert_called_once()
                argv = execute.call_args.args[0]
                self.assertEqual(argv[argv.index('--model') + 1], 'fixture-reviewer')
                self.assertEqual(argv[argv.index('--effort') + 1], 'low')
                self.assertIn(r.dumps(r.packet(self.state)), execute.call_args.args[2])
                saved = r.read_json(self.run/'state.json')
                self.assertEqual(saved['stage'], 'adjudicate')
                self.assertEqual(saved['status'], 'ready')
                self.assertEqual(saved['handoff_revision'], 1)
                self.assertEqual(len(saved['ledger']), 1)
                self.assertEqual(len(list((self.run/'calls').iterdir())), 1)
                self.assertIn('"stage": "adjudicate"', output.getvalue())
                self.assertIn(str(self.run/'handoff.md'), output.getvalue())

    def test_step_does_not_dispatch_or_recover_nonready_runs(self):
        self.use_passing_check()
        self.accept(self.response([]))
        self.accept(self.response([]))
        self.assertEqual(self.state['status'], 'complete')
        for status in ('blocked', 'interrupted', 'running', 'complete', 'unresolved',
                       'needs_user', 'awaiting_coordinator'):
            with self.subTest(status=status):
                self.state['status'] = status
                r.save(self.run, self.state)
                original = (self.run/'state.json').read_bytes()
                with patch.object(sys, 'argv', ['review_cli.py', 'step', str(self.run)]), \
                        patch.object(sys, 'stdout', new_callable=io.StringIO) as output, \
                        patch.object(r, 'advance') as advance:
                    r.main()
                advance.assert_not_called()
                self.assertEqual((self.run/'state.json').read_bytes(), original)
                self.assertEqual(list((self.run/'calls').iterdir()), [])
                self.assertIn(f'"status": "{status}"', output.getvalue())

    def test_step_rejects_stale_target_before_dispatch(self):
        (self.project/'calculator.py').write_text('changed after run creation')
        original = (self.run/'state.json').read_bytes()
        with patch.object(sys, 'argv', ['review_cli.py', 'step', str(self.run)]), \
                patch.object(sys, 'stdout', new_callable=io.StringIO), \
                patch.object(sys, 'stderr', new_callable=io.StringIO), \
                patch.object(r, 'execute_process') as execute, \
                self.assertRaises(SystemExit) as stopped:
            r.main()
        self.assertEqual(stopped.exception.code, 2)
        execute.assert_not_called()
        self.assertEqual((self.run/'state.json').read_bytes(), original)

    def test_claude_model_alias_records_resolved_model(self):
        call = self.root/'alias-call'
        call.mkdir()
        session = '11111111-1111-4111-8111-111111111111'
        response = self.response([])
        for requested, resolved in (
            ('opus', 'claude-opus-5-5'),
            ('best', 'claude-opus-5-5'),
            ('opusplan', 'claude-opus-5-5'),
            ('sonnet[1m]', 'claude-sonnet-4-6'),
            ('haiku', 'claude-3-5-haiku-20241022'),
            ('fable', 'claude-fable-5-2'),
        ):
            with self.subTest(requested=requested, resolved=resolved):
                self.state['agent_profile']['reviewer']['model'] = requested
                argv = r.cli_argv(self.state, call)
                self.assertEqual(argv[argv.index('--model')+1], requested)
                (call/'stdout.log').write_text(json.dumps({
                    'structured_output': response, 'session_id': session, 'modelUsage': {resolved: {}},
                }))
                data, returned_session, agent = r.extract_response(self.state, call)
                self.assertEqual((data, returned_session, agent['model']), (response, session, requested))
                self.assertEqual(agent['observed'], {'model': resolved, 'effort': None, 'source': 'Claude modelUsage'})

        for requested, reported in (
            ('opus', ['claude-sonnet-5-5']),
            ('opus', ['claude-opus-5-5', 'claude-opus-4-6']),
            ('claude-opus-5-5', ['claude-opus-4-6']),
        ):
            with self.subTest(requested=requested, reported=reported):
                self.state['agent_profile']['reviewer']['model'] = requested
                (call/'stdout.log').write_text(json.dumps({
                    'structured_output': response, 'session_id': session, 'modelUsage': dict.fromkeys(reported, {}),
                }))
                with self.assertRaisesRegex(r.ReviewError, 'Unexpected model in Claude usage'):
                    r.extract_response(self.state, call)

        # A pre-feature snapshot required the provider to report the literal requested ID.
        del self.state['reviewer_alias_usage']
        self.state['agent_profile']['reviewer']['model'] = 'opus'
        (call/'stdout.log').write_text(json.dumps({
            'structured_output': response, 'session_id': session, 'modelUsage': {'claude-opus-5-5': {}},
        }))
        with self.assertRaisesRegex(r.ReviewError, 'Unexpected model in Claude usage'):
            r.extract_response(self.state, call)

    def test_claude_fallback_model_rejected(self):
        call=self.root/'call'; call.mkdir()
        (call/'stdout.log').write_text(json.dumps({'structured_output':self.response([]),'session_id':str(__import__('uuid').uuid4()),'modelUsage':{'wrong-model':{}}}))
        with self.assertRaises(r.ReviewError): r.extract_response(self.state,call)

    def test_packet_references_current_and_preserves_retained_unicode_receipts(self):
        self.use_passing_check()
        receipt = self.state['checks'][0]
        receipt['output'] = 'Δ current ' * 50000
        old = dict(receipt, id='CHECK-0-R1-1', output='earlier receipt')
        self.state.update(cited_check_receipts={old['id']: old}, check_rerun_count=1)
        current = r.packet(self.state)
        catalog = current['evidence_catalog']
        self.assertEqual(catalog[old['id']], old)
        self.assertEqual(current['checks'][catalog[receipt['id']]['checks_index']], receipt)
        self.assertEqual(r.evidence_catalog(self.state)[receipt['id']], receipt)
        self.assertEqual(r.prompt(self.state).count('Δ current '), 50000)
        legacy = dict(self.state)
        legacy.pop('packet_version')
        self.assertEqual(r.packet(legacy)['evidence_catalog'][receipt['id']], receipt)
        self.assertEqual(r.prompt(legacy).count('Δ current '), 100000)

    def test_initial_schema_and_intake_own_the_same_fields(self):
        for mode in ('implementation', 'diff'):
            if mode == 'diff':
                self.start_diff()
            schema = r.provider_schema(self.state)
            argv = r.cli_argv(self.state, self.run/'calls')
            self.assertEqual(json.loads(argv[argv.index('--json-schema') + 1]), schema)
            validator = r.Draft202012Validator(schema)
            for valid in (self.response([]), self.response([finding()])):
                validator.validate(valid)
                r.validate_response(self.state, r.normalize_response(self.state, valid))
            for field, value in [('disposition', 'ACCEPTED'), ('verification_status', 'PASSED'),
                                 ('verification_evidence', ['SOURCE:calculator.py']), ('plan_markdown', 'text')]:
                invalid = self.response([finding()])
                (invalid if field == 'plan_markdown' else invalid['findings'][0])[field] = value
                self.assertFalse(validator.is_valid(invalid))
                with self.assertRaises(r.ReviewError):
                    r.validate_response(self.state, r.normalize_response(self.state, invalid))
            legacy = dict(self.state)
            legacy.pop('packet_version')
            self.assertNotIn('packet_version', r.packet(legacy))
            self.assertIn('ACCEPTED', r.provider_schema(legacy)['properties']['findings']['items']
                          ['properties']['disposition']['enum'])

    def test_numeric_id_uses_bounded_correction_with_field_diagnostic(self):
        for corrected in (True, False):
            self.run, self.state = r.initialize(copy.deepcopy(self.args))
            self.state['agent_fallbacks']['reviewer'] = []
            self.use_passing_check()
            invalid = self.response([dict(finding(), id=1)])
            config = {**r.agent_candidate(self.state, 'opus'), 'observed': {'source': 'fixture'}}
            outputs = [(invalid, None, config), (self.response([]) if corrected else invalid, None, config)]
            with patch.object(r, 'execute_process') as execute, patch.object(r, 'assert_claude_auth'), \
                    patch.object(r, 'extract_response', side_effect=outputs):
                if corrected:
                    r.advance(self.run, self.state)
                else:
                    with self.assertRaisesRegex(r.ContractResponseError, r'findings\[0\].id'):
                        r.advance(self.run, self.state)
            self.assertEqual(execute.call_count, 2)
            self.assertIn('findings[0].id', execute.call_args.args[2])
            self.assertEqual(len(self.state['response_corrections']), 1)
            self.assertEqual(self.state['handoff_revision'], int(corrected))
            self.assertEqual(len(self.state['response_rejections']), 1 if corrected else 2)

    def test_marked_guidance_and_stage_contracts(self):
        self.use_passing_check()
        self.to_repair()
        for mode, stages in [('implementation', ('review', 'adjudicate', 'repair', 'recheck')),
                             ('diff', ('review', 'adjudicate'))]:
            if mode == 'diff':
                self.start_diff()
            for stage in stages:
                with self.subTest(mode=mode, stage=stage):
                    state = dict(self.state, mode=mode, stage=stage)
                    text = r.prompt(state)
                    self.assertEqual(text.count('Prefer the smallest sufficient change'), int(stage != 'repair'))
                    self.assertEqual('Keep unsupported preferences' in text, stage == 'adjudicate')
                    self.assertEqual('Reuse existing coverage' in text, stage == 'repair')
                    self.assertEqual('Reopen settled concerns' in text, stage == 'recheck')
                    self.assertNotIn('Justify a new dependency', text)
                    schema = r.provider_schema(state)
                    validator = r.Draft202012Validator(schema)
                    response = self.repair_response() if stage == 'repair' else dict(self.response([]), stage=stage)
                    validator.validate(response)
                    self.assertFalse(validator.is_valid(dict(response, stage='research')))
                    if stage == 'repair':
                        self.assertIn(r.dumps(schema), text)

    def test_batched_literal_membership_preserves_distinct_line_breaks(self):
        names = ['a\rb', '[a] file', 'removed', 'partial']
        for name in names:
            (self.project/name).write_text('was\n')
        base = self.commit_fixture(*names)
        (self.project/'removed').unlink()
        (self.project/'partial').write_text('staged\n')
        subprocess.run(['git', 'add', 'partial'], cwd=self.project, check=True)
        (self.project/'partial').write_text('after\n')
        for name in ['a\nb', 'new name']:
            (self.project/name).write_text('new\n')
        scope = names + ['a\nb', 'new name']
        with patch.object(r.subprocess, 'run', wraps=subprocess.run) as calls:
            text = r.scoped_diff(self.project, base, scope)
        self.assertEqual(sum('ls-files' in c.args[0] for c in calls.call_args_list), 1)
        self.assertEqual([c.args[0][-1] for c in calls.call_args_list if '--no-index' in c.args[0]], scope[-2:])
        self.assertIn('deleted file mode', text)
        self.assertIn('+after', text)
        run = subprocess.run
        for failure in (None, subprocess.TimeoutExpired('git ls-files', 30), OSError('fixture launch failure')):
            def fail_listing(argv, *args, **kwargs):
                if 'ls-files' not in argv:
                    return run(argv, *args, **kwargs)
                if failure is not None:
                    raise failure
                return subprocess.CompletedProcess(argv, 1)

            with self.subTest(failure=failure), patch.object(r.subprocess, 'run', side_effect=fail_listing), \
                    self.assertRaisesRegex(r.ReviewError, 'Cannot determine tracked paths for the scoped diff'):
                r.scoped_diff(self.project, base, scope)

    def test_provider_schema_preserves_contract(self):
        self.assertNotIn('$schema', r.PROVIDER_SCHEMA)
        r.Draft202012Validator.check_schema(r.PROVIDER_SCHEMA)
        validator = r.Draft202012Validator(r.PROVIDER_SCHEMA)
        data = self.response([finding()])
        validator.validate(data)
        data.pop('handoff_revision')
        self.assertFalse(validator.is_valid(data))


    def test_adjudication_can_add_a_scoped_finding_without_mutating_existing_findings(self):
        existing = finding()
        self.state.update(stage='adjudicate', findings=[existing])
        data = self.response()
        data['findings'][0].update(
            disposition='ACCEPTED', rationale='The original defect remains supported.',
        )
        discovered = finding()
        discovered.update(
            id='FIND-002', location='test_calculator.py:4',
            evidence='Adjudication found a second in-scope defect in the reviewed source.',
            correction_recommended='Correct the second defect within the authorized scope.',
            acceptance_check='The focused regression covers the second defect.',
            disposition='ACCEPTED', rationale='Current scoped evidence establishes the missed gap.',
        )
        data['findings'].append(discovered)
        r.validate_response(self.state, data)
        invalid_cases = []
        omitted = copy.deepcopy(data)
        omitted['findings'].pop(0)
        invalid_cases.append(omitted)
        reordered = copy.deepcopy(data)
        reordered['findings'].reverse()
        invalid_cases.append(reordered)
        mutated = copy.deepcopy(data)
        mutated['findings'][0]['evidence'] = 'Changed existing evidence.'
        invalid_cases.append(mutated)
        duplicate = copy.deepcopy(data)
        duplicate['findings'].append(copy.deepcopy(duplicate['findings'][-1]))
        invalid_cases.append(duplicate)
        out_of_scope = copy.deepcopy(data)
        out_of_scope['findings'][-1]['location'] = 'outside.py:1'
        invalid_cases.append(out_of_scope)
        verified = copy.deepcopy(data)
        verified['findings'][-1].update(
            verification_status='PASSED', verification_evidence=['SOURCE:test_calculator.py'],
        )
        invalid_cases.append(verified)
        nonsequential = copy.deepcopy(data)
        nonsequential['findings'][-1]['id'] = 'FIND-003'
        invalid_cases.append(nonsequential)
        for invalid in invalid_cases:
            with self.assertRaises(r.ReviewError):
                r.validate_response(self.state, invalid)

        self.accept(data)
        self.assertEqual(self.state['stage'], 'repair')
        self.assertEqual([item['id'] for item in self.state['findings']], ['FIND-001', 'FIND-002'])
        self.assertEqual(self.state['findings'][0]['evidence'], existing['evidence'])


    def test_no_findings_cannot_bypass_configured_checks(self):
        r.perform_checks(self.run, self.state)
        self.assertNotEqual(self.state['checks'][0]['exit_code'], 0)
        self.accept(self.response([]))
        self.assertEqual(self.state['status'], 'unresolved')
        with self.assertRaises(r.ReviewError): self.accept(self.response([]))
        self.assertFalse((self.run/'final.md').exists())

    def test_check_rerun_preserves_receipts_and_invalidates_stale_handoffs(self):
        marker = self.root/'check-ready'
        self.state['check_commands'] = [[
            sys.executable, '-c',
            f'import pathlib,sys; sys.exit(0 if pathlib.Path({str(marker)!r}).exists() else 1)',
        ]]
        r.perform_checks(self.run, self.state)
        self.assertFalse(r.checks_pass(self.state))
        old_receipts = set((self.run/'checks').glob('*.json'))
        self.state.update(stage='adjudicate', findings=[finding()])
        stale = self.response()
        stale['findings'][0].update(disposition='ACCEPTED', rationale='Stale decision.')
        previous_revision = self.state['handoff_revision']
        marker.write_text('ready')

        r.rerun_checks(self.run, self.state)

        self.assertEqual(self.state['handoff_revision'], previous_revision + 1)
        self.assertTrue(r.checks_pass(self.state))
        self.assertEqual(self.state['checks'][0]['id'], 'CHECK-0-R1-1')
        self.assertTrue(old_receipts < set((self.run/'checks').glob('*.json')))
        artifact = r.read_json(self.run/'artifacts/revision-001.json')
        self.assertNotEqual(artifact['checks_before'][0]['exit_code'], 0)
        self.assertEqual(artifact['checks_after'][0]['exit_code'], 0)
        self.assertEqual(self.state['ledger'][-1]['stage'], 'rerun-checks')
        with self.assertRaises(r.ReviewError):
            r.validate_response(self.state, stale)

    def test_check_rerun_reopens_only_check_blocked_finalization(self):
        self.state['check_commands'] = [[sys.executable, '-c', 'pass']]
        self.state.update(stage='finalize', status='unresolved', findings=[],
                          error='Configured checks are missing or failing; no successful completion is claimed.')
        r.rerun_checks(self.run, self.state)
        self.assertEqual(self.state['status'], 'ready')
        self.assertIsNone(self.state['error'])
        self.assertEqual(self.state['stage'], 'finalize')

    def test_check_rerun_rejects_changed_targets_and_write_stages(self):
        self.state.update(stage='repair', status='ready')
        with self.assertRaisesRegex(r.ReviewError, 'read-only recoverable'):
            r.rerun_checks(self.run, self.state)
        self.state.update(stage='adjudicate', status='blocked')
        (self.project/'calculator.py').write_text('changed')
        before = self.state['handoff_revision']
        with self.assertRaisesRegex(r.ReviewError, 'Project changed'):
            r.rerun_checks(self.run, self.state)
        self.assertEqual(self.state['handoff_revision'], before)

    def test_parser_exposes_check_rerun(self):
        args = r.build_parser().parse_args(['rerun-checks', str(self.run)])
        self.assertEqual(args.action, 'rerun-checks')

    def test_old_check_receipts_do_not_prove_new_target(self):
        self.state['checks'] = [{'argv': self.state['check_commands'][0], 'exit_code': 0,
                                'target_fingerprint': '0'*64}]
        self.assertFalse(r.checks_pass(self.state))


    def test_context_revision_prevents_replay_after_user_decision(self):
        self.state['stage'] = 'adjudicate'
        stale = self.response([])
        self.state['requirements'] += '\nActual user decision.'
        self.state['handoff_revision'] += 1
        with self.assertRaises(r.ReviewError): r.validate_response(self.state, stale)

    def test_reordering_cannot_transfer_dispositions(self):
        first, second = finding(), finding()
        first.update(disposition='ACCEPTED', rationale='Accepted defect.')
        second.update(id='FIND-002', disposition='REJECTED', rationale='Rejected defect.')
        self.state.update(stage='repair', findings=[first, second])
        data = self.response([second, first])
        r.validate_response(self.state, data)
        data['findings'][0]['disposition'] = 'ACCEPTED'
        data['findings'][1]['disposition'] = 'REJECTED'
        with self.assertRaises(r.ReviewError): r.validate_response(self.state, data)

    def test_reconcile_preserves_orphan_and_resets_verification(self):
        self.to_repair()
        self.state['status'] = 'running'
        r.save(self.run, self.state)
        p = self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        with patch.object(r, 'save', side_effect=OSError('Simulated interrupted state save')):
            with self.assertRaises(OSError): self.accept(self.repair_response())
        self.state = r.read_json(self.run/'state.json')
        r.reconcile(self.run, self.state, 'Inspected scoped numerical fix after interrupted persistence.')
        self.assertEqual(self.state['ledger'][-1]['orphaned_artifacts'], ['revision-003'])
        self.assertEqual(self.state['findings'][0]['verification_status'], 'UNVERIFIED')
        self.assertTrue(r.checks_pass(self.state))
        data = self.response()
        data['findings'][0].update(verification_status='PASSED', verification_evidence=['CHECK-1-1'], rationale='Rechecked the recovered revision.')
        self.accept(data)
        self.assertEqual(self.state['stage'], 'finalize')
        self.assertTrue((self.run/'artifacts/revision-005.json').is_file())

    def test_timeout_records_process_exit_and_blocks_checks(self):
        self.state['check_commands'] = [[sys.executable, '-c', 'import time; time.sleep(20)']]
        self.state['timeout'] = 0.1
        with self.assertRaises(r.ReviewError): r.perform_checks(self.run, self.state)
        saved = r.read_json(self.run/'state.json')
        self.assertEqual(saved['status'], 'blocked')
        self.assertEqual(saved['checks'], [])
        receipts = list((self.run/'checks').glob('*/process.json'))
        self.assertEqual(len(receipts), 1)
        self.assertIsNotNone(r.read_json(receipts[0])['exit_code'])

    def test_installed_symlink_resources_and_idempotence(self):
        destination = self.root/'global-skills'
        argv = [sys.executable, str(ROOT/'scripts/install_skills.py'), '--skills-dir', str(destination)]
        for _ in range(2):
            result = subprocess.run(argv, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        for name in ('review-plan','review-implementation','review-handoff','review-diff','review-delivery','review-suite-eval'):
            self.assertTrue((destination/name/'references/cli.md').is_file())
        (destination/'review-handoff').unlink()
        (destination/'review-handoff').mkdir()
        (destination/'review-plan').unlink()
        result = subprocess.run(argv, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((destination/'review-handoff').is_dir())
        self.assertFalse((destination/'review-handoff').is_symlink())
        self.assertFalse((destination/'review-plan').exists())

    def test_installer_preserves_saved_skill_profiles(self):
        source = self.root/'installer-source'
        (source/'scripts').mkdir(parents=True)
        (source/'scripts/install_skills.py').write_text((ROOT/'scripts/install_skills.py').read_text())
        for name in ('review-plan', 'review-implementation', 'review-handoff', 'review-diff', 'review-delivery', 'review-suite-eval'):
            skill = source/'skills'/name
            skill.mkdir(parents=True)
            (skill/'SKILL.md').write_text(f'---\nname: {name}\ndescription: Fixture.\n---\n')
        profiles = {'review-plan': {
            'reviewer': {'model': 'claude-custom', 'effort': 'medium'},
        }}
        (source/'runtime.local.json').write_text(json.dumps({'skills': profiles}))
        result = subprocess.run([
            sys.executable, str(source/'scripts/install_skills.py'),
            '--skills-dir', str(self.root/'installed-skills'), '--codex-bin', sys.executable,
        ], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        saved = json.loads((source/'runtime.local.json').read_text())
        self.assertEqual(saved['skills'], profiles)
        self.assertEqual(saved['codex_binary'], str(Path(sys.executable).resolve()))

    def test_child_keeps_lock_after_parent_context_closes(self):
        with r.project_lock(self.project):
            child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(20)'],
                                     pass_fds=(r.ACTIVE_LOCK.fileno(),))
        try:
            with self.assertRaises(r.ReviewError):
                with r.project_lock(self.project): pass
        finally:
            child.terminate()
            child.wait(timeout=5)
        with r.project_lock(self.project): pass

    def test_failed_checkpoint_does_not_double_count_repair(self):
        self.to_repair()
        before = copy.deepcopy(self.state)
        p = self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        with patch.object(r, 'save', side_effect=OSError('Simulated interrupted state save')):
            with self.assertRaises(OSError): self.accept(self.repair_response())
        self.assertEqual(self.state, before)

    def test_final_view_regenerates_from_accepted_artifact(self):
        self.use_passing_check()
        self.accept(self.response([]))
        self.accept(self.response([]))
        self.assertEqual([entry['stage'] for entry in self.state['ledger']], ['review', 'finalize'])
        expected = (self.run/'final.md').read_text()
        (self.run/'final.md').write_text('Interrupted derived output')
        r.render(self.run, self.state)
        self.assertEqual((self.run/'final.md').read_text(), expected)

    def test_background_child_blocks_next_stage(self):
        call = self.root/'background-call'; call.mkdir()
        next_call = self.root/'next-call'; next_call.mkdir()
        script = 'import subprocess,sys; subprocess.Popen([sys.executable,"-c","import time; time.sleep(20)"])'
        group = None
        try:
            with r.project_lock(self.project):
                with self.assertRaises(r.ReviewError):
                    r.execute_process([sys.executable,'-c',script], self.root, '', call, 10)
                group = r.read_json(call/'started.json')['process_group']
                with self.assertRaises(r.ReviewError):
                    r.execute_process([sys.executable,'-c','pass'], self.root, '', next_call, 10)
                self.assertFalse((next_call/'started.json').exists())
        finally:
            if group is not None: os.killpg(group, signal.SIGTERM)

    def test_provider_schema_omits_catalog_enum_and_validation_limits_references(self):
        self.state['stage'] = 'recheck'
        # Issue #67 shape: 30 scoped sources sharing a long prefix plus 4 checks.
        catalog = {**{f'SOURCE:frontend/components/reports/file-{i}.tsx': {} for i in range(30)},
                   **{f'CHECK-0-{i}': {} for i in range(4)}}
        with patch.object(r, 'evidence_catalog', return_value=catalog):
            evidence = (r.provider_schema(self.state)['properties']['findings']['items']
                        ['properties']['verification_evidence'])
        self.assertNotIn('enum', evidence['items'])
        self.assertNotIn('maxItems', evidence)
        with patch.object(r, 'evidence_catalog', return_value={}):
            evidence = (r.provider_schema(self.state)['properties']['findings']['items']
                        ['properties']['verification_evidence'])
        self.assertEqual(evidence['maxItems'], 0)
        self.state.update(stage='recheck', findings=[finding()])
        data = self.response()
        data['findings'][0]['verification_evidence'] = ['SOURCE:calculator.py']
        r.validate_response(self.state, data)
        data['findings'][0]['verification_evidence'] = ['SOURCE:calculator.py:5: explanatory prose']
        with self.assertRaisesRegex(r.ReviewError, 'unavailable or stale'):
            r.validate_response(self.state, data)

    def test_adjudication_ignores_echoed_definitions_and_new_finding_evidence(self):
        self.accept(self.response([finding()]))
        data = self.response()
        data['findings'][0].update(disposition='ACCEPTED', rationale='Supported by scoped source.',
                                   location='calculator.py:5-6', evidence='Echoed paraphrase.')
        added = finding()
        added.update(id='FIND-002', location='test_calculator.py:4', disposition='ACCEPTED',
                     rationale='Missed scoped gap.', verification_status='FAILED',
                     verification_evidence=['SOURCE:test_calculator.py'])
        data['findings'].append(added)
        self.assertIn('retains saved definitions', r.prompt(self.state))
        self.accept(data)
        self.assertEqual(self.state['stage'], 'repair')
        saved, new = self.state['findings']
        self.assertEqual((saved['location'], saved['evidence']), (finding()['location'], finding()['evidence']))
        self.assertEqual((new['verification_status'], new['verification_evidence']), ('UNVERIFIED', []))
        artifact = r.read_json(self.run/'artifacts/revision-002.json')
        self.assertEqual(artifact['submitted_response']['findings'][0]['location'], 'calculator.py:5-6')

    def test_recheck_keeps_saved_location_after_repair_moves_lines(self):
        self.to_repair()
        p = self.project/'calculator.py'
        p.write_text(p.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(self.repair_response())
        data = self.response()
        data['findings'][0].update(location='calculator.py:5-9', verification_status='PASSED',
                                   verification_evidence=['SOURCE:calculator.py', 'CHECK-1-1'],
                                   rationale='Current source and fixture check agree.')
        invented = copy.deepcopy(data)
        invented['findings'][0]['verification_evidence'] = ['SOURCE:missing.py']
        with self.assertRaisesRegex(r.ContractResponseError, 'unavailable or stale'):
            self.accept(invented)
        self.accept(data)
        self.assertEqual(self.state['stage'], 'finalize')
        self.assertEqual(self.state['findings'][0]['location'], finding()['location'])
        self.assertEqual(self.state['findings'][0]['verification_status'], 'PASSED')

    def test_contract_rejection_reprompts_once_then_falls_back(self):
        for dispositions, calls in ((['OPEN', 'ACCEPTED'], 2), (['OPEN'] * 4, 4)):
            with self.subTest(dispositions=dispositions):
                self.run, self.state = r.initialize(copy.deepcopy(self.args))
                self.use_passing_check()
                self.state.update(stage='adjudicate', findings=[finding()])
                r.save(self.run, self.state)
                prompts, pending = [], list(dispositions)

                def execute(argv, cwd, content, call_dir, timeout):
                    prompts.append((argv, content))

                def extract(state, call_dir):
                    data = self.response()
                    data['findings'][0].update(disposition=pending.pop(0), rationale='Fixture disposition.')
                    return data, None, {**r.agent_candidate(state, 'astra'), 'observed': {'source': 'fixture'}}
                with patch.object(r, 'execute_process', side_effect=execute), \
                        patch.object(r, 'extract_response', side_effect=extract):
                    if calls == 2:
                        r.advance(self.run, self.state)
                    else:
                        with self.assertRaises(r.ContractResponseError):
                            r.advance(self.run, self.state)
                self.assertEqual(len(prompts), calls)
                self.assertNotIn('PREVIOUS RESPONSE REJECTED', prompts[0][1])
                self.assertIn('PREVIOUS RESPONSE REJECTED', prompts[1][1])
                self.assertIn('Adjudication must decide', prompts[1][1])
                self.assertIn('Correction at adjudicate', (self.run/'handoff.md').read_text())
                if calls == 2:
                    self.assertEqual(self.state['stage'], 'repair')
                    self.assertEqual(len(self.state['response_corrections']), 1)
                    self.assertEqual(self.state.get('fallback_history', []), [])
                else:
                    self.assertEqual(self.state['status'], 'blocked')
                    self.assertEqual(len(self.state['response_corrections']), 2)
                    self.assertEqual(len(self.state['fallback_history']), 1)
                    self.assertIn('gpt-6.2-sol', prompts[2][0])
                    self.assertIn('PREVIOUS RESPONSE REJECTED', prompts[2][1])
        with patch.object(r, 'execute_process') as execute, \
                patch.object(r, 'extract_response', side_effect=r.ReviewError('Unexpected model in Claude usage')):
            self.state.update(status='ready', handoff_revision=self.state['handoff_revision'] + 1)
            with self.assertRaises(r.HandoffResponseError):
                r.advance(self.run, self.state)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(len(self.state['response_corrections']), 2)

    def test_failing_finalize_precondition_blocks_without_correction_or_fallback(self):
        self.state.update(stage='finalize', findings=[])
        r.perform_checks(self.run, self.state)
        self.assertFalse(r.checks_pass(self.state))
        config = {**r.agent_candidate(self.state, 'astra'), 'observed': {'source': 'fixture'}}
        with patch.object(r, 'execute_process') as execute, \
                patch.object(r, 'extract_response', return_value=(self.response(), None, config)):
            with self.assertRaisesRegex(r.ReviewError, 'all configured checks passing') as raised:
                r.advance(self.run, self.state)
        self.assertNotIsInstance(raised.exception, r.HandoffResponseError)
        self.assertEqual(execute.call_count, 1)
        self.assertEqual(self.state['status'], 'blocked')
        self.assertNotIn('response_corrections', self.state)
        self.assertEqual(self.state.get('fallback_history', []), [])

    def test_retry_records_bounded_timeout_change(self):
        self.use_passing_check()
        self.state.update(stage='adjudicate', status='blocked', findings=[finding()])
        r.save(self.run, self.state)
        for value in ('0', '14401'):
            with patch.object(sys, 'argv', ['review_cli.py', 'retry', str(self.run), '--timeout', value]), \
                    patch('sys.stderr', io.StringIO()), self.assertRaises(SystemExit):
                r.main()
        self.assertEqual(r.read_json(self.run/'state.json')['status'], 'blocked')
        with patch.object(sys, 'argv', ['review_cli.py', 'retry', str(self.run), '--timeout', '7200']), \
                patch('sys.stdout', io.StringIO()):
            r.main()
        saved = r.read_json(self.run/'state.json')
        self.assertEqual((saved['status'], saved['timeout']), ('ready', 7200))
        self.assertEqual(saved['timeout_history'], [{'stage': 'adjudicate', 'handoff_revision': saved['handoff_revision'],
                                                     'from': 60, 'to': 7200}])
        self.assertIn('Timeout at adjudicate: 60 → 7200 seconds.', (self.run/'handoff.md').read_text())
        self.assertEqual(r.packet(saved)['timeout'], 7200)


class InventoryLimitTests(unittest.TestCase):
    def test_file_limit_applies_only_outside_git(self):
        with tempfile.TemporaryDirectory() as temp:
            for name in ('repo', 'plain'):
                project = Path(temp).resolve()/name
                project.mkdir()
                for index in range(3):
                    (project/f'{index}.txt').write_text('x')
            repo, plain = Path(temp).resolve()/'repo', Path(temp).resolve()/'plain'
            subprocess.run(['git', 'init', '-q', str(repo)], check=True)
            with patch.object(r, 'NON_GIT_FILE_LIMIT', 2):
                self.assertEqual(r.project_files(repo), ['0.txt', '1.txt', '2.txt'])
                with self.assertRaisesRegex(r.ReviewError, 'Project inventory exceeds'):
                    r.project_files(plain)


if __name__=='__main__': unittest.main()
