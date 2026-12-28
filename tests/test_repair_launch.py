"""Writer startup recovery through public commands; local children, no providers."""
import copy
import io
import json
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_codex_launch import STARTUP
from test_mechanics import MechanicsFixture
import test_review_cli as fixtures

r = fixtures.r


class RepairLaunchTests(MechanicsFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        binary = self.root / 'codex-fixture'
        binary.write_text('#!' + sys.executable + '\nimport sys\nsys.stdin.read()\n'
                          'print(' + repr(STARTUP) + ',file=sys.stderr)\nsys.exit(1)\n')
        binary.chmod(0o700)
        self.state['codex_binary'] = str(binary)
        self.state['agent_profile']['implementer'] = {'model': 'gpt-6.1-sol', 'effort': 'xhigh'}
        self.state['agent_providers']['implementer'] = 'codex'
        self.use_passing_check()
        self.to_repair()
        self.ready = copy.deepcopy(self.state)

    def command(self, action, *extra, failed=False):
        output = io.StringIO()
        with patch.object(sys, 'argv', ['review_cli.py', action, str(self.run), *extra]), \
                patch('sys.stdout', output), patch('sys.stderr', output):
            if failed:
                with self.assertRaises(SystemExit) as exc:
                    r.main()
                self.assertEqual(exc.exception.code, 2)
            else:
                r.main()
        return output.getvalue()

    def fail_startup(self):
        self.command('step', failed=True)
        self.state = r.read_json(self.run / 'state.json')
        self.assertEqual((self.state['stage'], self.state['status']), ('repair', 'interrupted'))
        return self.run / 'calls/001-repair'

    def test_recover_preserves_lock_checks_profiles_and_failure_receipts(self):
        call = self.fail_startup()
        old = {p: p.read_bytes() for p in call.rglob('*') if p.is_file()}
        with patch.object(r, 'execute_process') as execute, patch.object(r, 'perform_checks') as checks:
            self.command('recover-startup')
        execute.assert_not_called(); checks.assert_not_called()
        after = r.read_json(self.run / 'state.json')
        for key in ('ledger', 'checks', 'agent_profile', 'handoff_revision', 'target_fingerprint', 'round', 'sessions'):
            self.assertEqual(after[key], self.ready[key])
        self.assertEqual(after['status'], 'ready')
        self.assertEqual(len(after['startup_recoveries']), 1)
        self.assertIn(f'- Startup recovery at revision {after["handoff_revision"]}: {call}; '
                      'no dispatch or repair pass consumed.', (self.run / 'handoff.md').read_text())
        for path, content in old.items():
            self.assertEqual(path.read_bytes(), content)
        before = (self.run / 'state.json').read_bytes()
        self.command('recover-startup', failed=True)
        self.assertEqual((self.run / 'state.json').read_bytes(), before)

    def test_empty_final_message_is_preserved_as_a_receipt(self):
        call = self.fail_startup()
        output = call / 'last-message.json'
        output.touch()
        self.command('recover-startup')
        event = r.read_json(self.run / 'startup-recovery-001-repair.json')
        self.assertEqual(event['receipts'][output.name], r.digest(b''))
        self.assertEqual(output.read_bytes(), b'')

    def test_nonregular_final_message_refuses_recovery(self):
        call = self.fail_startup()
        output = call / 'last-message.json'
        empty = self.root / 'empty-message'
        empty.touch()
        output.symlink_to(empty)
        self.command('recover-startup', failed=True)
        empty.unlink()
        self.command('recover-startup', failed=True)
        output.unlink()
        os.mkfifo(output)
        self.command('recover-startup', failed=True)
        self.assertFalse(list(self.run.glob('startup-recovery-*')))

    def test_startup_requires_frozen_packet_version(self):
        self.fail_startup()
        original = self.run/'original.json'
        saved = r.read_json(original)
        self.assertEqual(saved['packet_version'], 2)
        for marker in (None, False, 2.0, 3, '2', 'absent'):
            with self.subTest(marker=marker):
                altered = {**saved, 'packet_version': marker}
                if marker == 'absent':
                    del altered['packet_version']
                original.write_text(r.dumps(altered))
                self.command('recover-startup', failed=True)
        original.write_text(r.dumps(saved))
        self.command('recover-startup')

    def test_recover_accepts_historical_receipts_without_provider_snapshot(self):
        # Runs saved before agent_providers recorded prompts without that packet field.
        del self.state['packet_version']
        original = r.read_json(self.run/'original.json')
        del original['packet_version']
        (self.run/'original.json').write_text(r.dumps(original))
        del self.state['agent_providers']
        r.save(self.run, self.state)
        call = self.fail_startup()
        self.assertNotIn('"agent_providers"', (call / 'prompt.txt').read_text())
        old = {p: p.read_bytes() for p in call.rglob('*') if p.is_file()}
        prompt = call / 'prompt.txt'
        prompt.write_bytes(old[prompt] + b'changed')
        before = (self.run / 'state.json').read_bytes()
        self.command('recover-startup', failed=True)
        self.assertEqual((self.run / 'state.json').read_bytes(), before)
        prompt.write_bytes(old[prompt])
        with patch.object(r, 'execute_process') as execute, patch.object(r, 'perform_checks') as checks:
            self.command('recover-startup')
        execute.assert_not_called(); checks.assert_not_called()
        after = r.read_json(self.run / 'state.json')
        self.assertEqual((after['stage'], after['status'], after['round']), ('repair', 'ready', 0))
        self.assertNotIn('agent_providers', after)
        for path, content in old.items():
            self.assertEqual(path.read_bytes(), content)

    def test_recovery_rejects_missing_changed_or_ambiguous_call_receipts(self):
        call = self.fail_startup()
        cases = {
            'stderr.log': b'unknown failure\n', 'stdout.log': b'model output\n',
            'invocation.json': b'{}', 'agent.json': b'{}', 'provider-schema.json': b'{}',
            'input-transport.json': b'{}', 'prompt.txt': b'changed', 'stdin.txt': b'changed',
            'process.json': json.dumps({'exit_code': 1, 'interruption': 'TimeoutExpired'}).encode(),
            'started.json': b'{"pid":1,"process_group":1}',
        }
        for name, value in cases.items():
            with self.subTest(name=name):
                path = call / name; original = path.read_bytes()
                path.write_bytes(value)
                before = (self.run / 'state.json').read_bytes()
                self.command('recover-startup', failed=True)
                self.assertEqual((self.run / 'state.json').read_bytes(), before)
                path.write_bytes(original)
        for process in ({'exit_code': 1, 'interruption': 'TimeoutExpired', 'elapsed_seconds': 0.1},
                        {'exit_code': 0, 'interruption': None, 'elapsed_seconds': 0.1}):
            with self.subTest(process=process):
                path = call / 'process.json'; original = path.read_bytes()
                path.write_text(json.dumps(process))
                before = (self.run / 'state.json').read_bytes()
                output = self.command('recover-startup', failed=True)
                self.assertIn('not a recognized startup-only failure', output)
                self.assertEqual((self.run / 'state.json').read_bytes(), before)
                path.write_bytes(original)
        state = r.read_json(self.run / 'state.json')
        malformed = copy.deepcopy(state); malformed['last_call'] = None
        r.save(self.run, malformed)
        self.command('recover-startup', failed=True)
        r.save(self.run, state)
        path = call / 'last-message.json'; path.write_text('{}')
        self.command('recover-startup', failed=True)

    def test_recovery_rejects_receipt_symlinks_and_live_groups(self):
        call = self.fail_startup()
        path = call / 'stderr.log'; original = path.read_bytes()
        other = self.root / 'saved-stderr'; other.write_bytes(original)
        path.unlink(); path.symlink_to(other)
        self.command('recover-startup', failed=True)
        path.unlink(); path.write_bytes(original)
        lock = self.lock_root / f'agent-review-locks-{os.getuid()}' / (r.digest(str(self.project)) + '.lock')
        lock.write_text('')
        with patch.object(r, 'group_alive', return_value=True):
            output = self.command('recover-startup', failed=True)
        self.assertIn('Startup recovery requires a stopped original process group', output)
        self.assertFalse(list(self.run.glob('startup-recovery-*')))
        event = self.run / 'startup-recovery-001-repair.json'
        event.symlink_to(other)
        self.command('recover-startup', failed=True)
        self.assertTrue(event.is_symlink())
        self.assertEqual(other.read_bytes(), original)

    def test_recovery_rejects_scoped_or_unscoped_content_drift(self):
        self.fail_startup()
        for name in ('calculator.py', 'unrelated.txt'):
            with self.subTest(name=name):
                path = self.project / name; old = path.read_bytes() if path.exists() else None
                path.write_text('changed')
                self.command('recover-startup', failed=True)
                if old is None:
                    path.unlink()
                else:
                    path.write_bytes(old)
        self.assertFalse(list(self.run.glob('startup-recovery-*')))

    def test_recovery_rejects_index_drift(self):
        self.fail_startup()
        subprocess.run(['git', '-C', str(self.project), 'add', 'calculator.py'], check=True)
        self.command('recover-startup', failed=True)

    def test_recovery_rejects_head_drift(self):
        self.fail_startup()
        self.commit_fixture('calculator.py')
        self.command('recover-startup', failed=True)

    def test_recovery_and_launch_reject_invalid_locks_checks_and_sessions(self):
        self.fail_startup()
        original = r.read_json(self.run / 'state.json')
        for key, value in [('checks', []), ('checks', [None]), ('round', 1),
                           ('sessions', {'sol': 'uncertain-session'}), ('ledger', [])]:
            with self.subTest(key=key, value=value):
                state = copy.deepcopy(original); state[key] = value
                r.save(self.run, state)
                with patch.object(r, 'execute_process') as execute:
                    self.command('recover-startup', failed=True)
                    state['status'] = 'ready'; r.save(self.run, state)
                    self.command('step', '--codex-repair-only', failed=True)
                execute.assert_not_called()
        r.save(self.run, original)

    def test_guard_rejects_other_stages_external_coordination_and_combined_flags(self):
        for stage in ('review', 'adjudicate', 'recheck', 'finalize'):
            state = copy.deepcopy(self.ready); state['stage'] = stage
            r.save(self.run, state)
            with patch.object(r, 'execute_process') as execute:
                self.command('step', '--codex-repair-only', failed=True)
            execute.assert_not_called()
        r.save(self.run, self.ready)
        for extra in ('--external-coordinator', '--codex-read-only', '--reviewer-only'):
            with patch.object(r, 'execute_process') as execute:
                self.command('step', '--codex-repair-only', extra, failed=True)
            execute.assert_not_called()

    def test_guard_accepts_one_repair_defers_checks_and_retains_independent_recheck(self):
        self.fail_startup(); self.command('recover-startup')
        with self.fake_dispatch()[0] as execute, self.fake_dispatch()[1], \
                patch.object(r, 'perform_checks') as checks, patch.object(r, 'finish_local') as finish:
            self.command('step', '--codex-repair-only')
        execute.assert_called_once(); checks.assert_not_called(); finish.assert_not_called()
        argv = execute.call_args.args[0]
        for setting in ('--ignore-user-config', 'model_reasoning_effort="xhigh"',
                        'sandbox_mode="workspace-write"', 'approval_policy="never"', 'agents.enabled=false',
                        'sandbox_workspace_write.network_access=false',
                        'sandbox_workspace_write.exclude_slash_tmp=true',
                        'sandbox_workspace_write.exclude_tmpdir_env_var=true',
                        'sandbox_workspace_write.writable_roots=' + json.dumps([str(self.project)])):
            self.assertIn(setting, argv)
        self.assertEqual(argv[argv.index('--model') + 1], 'gpt-6.1-sol')
        self.assertNotIn('resume', argv)
        self.state = r.read_json(self.run / 'state.json')
        self.assertEqual((self.state['stage'], self.state['status'], self.state['round']), ('recheck', 'blocked', 1))
        self.assertFalse(self.state['checks'])
        self.command('step', '--codex-repair-only', failed=True)
        self.command('retry')
        self.state = r.read_json(self.run / 'state.json')
        self.assertTrue(r.checks_pass(self.state))
        self.assertEqual(self.state['stage'], 'recheck')
        boundary = r.read_json(self.run / 'calls/002-repair/launch-boundary.json')
        self.assertEqual(boundary['boundary'], 'codex-repair-only')
        self.assertTrue(boundary['single_attempt'])

    def test_guard_does_not_retry_failed_writer_or_run_checks(self):
        with patch.object(r, 'execute_process', side_effect=r.ProviderCallError('rate_limit')) as execute, \
                patch.object(r, 'request_correction') as correction, patch.object(r, 'select_fallback') as fallback, \
                patch.object(r, 'perform_checks') as checks:
            self.command('step', '--codex-repair-only', failed=True)
        execute.assert_called_once(); correction.assert_not_called(); fallback.assert_not_called(); checks.assert_not_called()
        self.command('recover-startup', failed=True)

    def test_initial_failing_check_does_not_prevent_its_locked_repair(self):
        self.state['check_commands'] = [[sys.executable, '-c', 'raise SystemExit(1)']]
        r.perform_checks(self.run, self.state)
        # The changed check contract must be freshly adjudicated, not edited under a lock.
        self.state['stage'] = 'adjudicate'
        self.accept(self.response())
        with self.fake_dispatch()[0] as execute, self.fake_dispatch()[1]:
            self.command('step', '--codex-repair-only')
        execute.assert_called_once()
        self.assertEqual(r.read_json(self.run / 'state.json')['status'], 'blocked')

    def test_guard_keeps_existing_postwrite_scope_protection(self):
        def write_outside_scope(*_args, **_kwargs):
            (self.project / 'unrelated.txt').write_text('unauthorized')
        def extract(state, _call):
            self.state = state
            model, effort = r.agent_settings(state, 'sol')
            return self.repair_response(), None, {'model': model, 'effort': effort}
        with patch.object(r, 'execute_process', side_effect=write_outside_scope), \
                patch.object(r, 'extract_response', side_effect=extract):
            self.command('step', '--codex-repair-only', failed=True)
        after = r.read_json(self.run / 'state.json')
        self.assertEqual((after['stage'], after['status'], after['round']), ('repair', 'interrupted', 0))
        self.command('recover-startup', failed=True)


class WriterFallbackTests(MechanicsFixture, unittest.TestCase):
    command = RepairLaunchTests.command
    backup = {'provider': 'claude', 'model': 'claude-opus-5-6', 'effort': 'high'}

    def setUp(self):
        super().setUp()
        self.codex = self.root / 'codex-fixture'
        self.claude = self.root / 'claude-fixture'
        self.reject()
        self.state.update(codex_binary=str(self.codex), claude_binary=str(self.claude))
        self.use_passing_check()
        self.to_repair()
        self.claude.write_text(
            '#!' + sys.executable + '\nimport json, sys, uuid\nfrom pathlib import Path\n'
            'if sys.argv[1]=="auth": print(json.dumps({"loggedIn":True})); sys.exit(0)\n'
            'sys.stdin.read()\np=Path("calculator.py")\n'
            'p.write_text(p.read_text().replace("(len(values) + 1)", "len(values)"))\n'
            'print(json.dumps({"session_id":str(uuid.uuid4()),"modelUsage":{"claude-opus-5-6":{}},'
            '"structured_output":' + repr(self.repair_response()) + '}))\n')
        self.claude.chmod(0o700)

    def reject(self, extra='', message='Error: rate limit exceeded'):
        self.codex.write_text('#!' + sys.executable + '\nimport sys\nfrom pathlib import Path\n'
                              'sys.stdin.read()\n' + extra + '\nprint(' + repr(message) + ', file=sys.stderr)\nsys.exit(1)\n')
        self.codex.chmod(0o700)

    def test_capacity_switch_records_receipts_and_one_scoped_repair(self):
        for view in (self.state, r.read_json(self.run / 'original.json'), r.packet(self.state),
                     r.status_payload(self.run, self.state)):
            self.assertEqual(view['agent_fallbacks']['implementer'], [self.backup])
        self.assertIn('Fallback implementer', self.command('step'))
        saved = r.read_json(self.run / 'state.json')
        self.assertEqual((saved['stage'], saved['status'], saved['round']), ('recheck', 'ready', 1))
        self.assertEqual(saved['handoff_revision'], self.state['handoff_revision'] + 1)
        self.assertTrue(r.checks_pass(saved))
        event, = saved['fallback_history']
        self.assertEqual((event['stage'], event['from'], event['to']),
                         ('repair', r.agent_candidate(self.state, 'sol'), self.backup))
        self.assertEqual(event['startup_evidence']['receipts']['stdout.log'], r.digest(b''))
        self.assertEqual(saved['ledger'][-1]['agent']['observed']['model'], self.backup['model'])
        self.assertIn('Fallback at repair', (self.run / 'handoff.md').read_text())
        call = self.run / 'calls/002-repair'
        self.assertEqual(r.read_json(call / 'agent.json'), self.backup)
        argv = r.read_json(call / 'invocation.json')['argv']
        self.assertNotIn('--resume', argv)
        self.assertEqual(argv[argv.index('--tools') + 1], 'Read,Glob,Grep,Edit,Write')
        self.assertEqual(argv[argv.index('--effort') + 1], 'high')
        settings = json.loads(argv[argv.index('--settings') + 1])
        self.assertEqual(settings['permissions']['allow'], [f'Edit(/{self.project}/{p})' for p in saved['scope']])
        self.assertIn('The helper runs the locked checks', (call / 'prompt.txt').read_text())
        review = r.cli_argv(saved, self.run)
        self.assertNotIn('--resume', review)
        self.assertEqual(review[review.index('--tools') + 1], 'Read,Glob,Grep')
        self.assertEqual([e['stage'] for e in saved['ledger']], ['review', 'adjudicate', 'repair'])

    def test_ambiguous_exit_drift_and_guarded_launch_never_switch(self):
        for extra, message, flags in (
                ('print(\'{"type":"thread.started"}\')', 'rate limit exceeded', []),
                ('', 'permission denied: rate limit exceeded', []),
                ('', 'rate limit exceeded after edits', []),
                ('Path(sys.argv[sys.argv.index("--output-last-message")+1]).write_text("{}")', 'rate_limit', []),
                ('', 'rate_limit', ['--codex-repair-only']),
                (f'Path({str(self.project / "calculator.py")!r}).write_text("partial")', 'rate_limit', [])):
            with self.subTest(extra=extra, message=message, flags=flags):
                r.save(self.run, self.state)
                self.reject(extra, message)
                with patch.object(r, 'assert_claude_auth') as auth:
                    self.command('step', *flags, failed=True)
                auth.assert_not_called()
                saved = r.read_json(self.run / 'state.json')
                self.assertEqual((saved['status'], saved['fallback_history']), ('interrupted', []))

    def test_backup_revalidates_evidence_after_auth_pause_and_never_replays(self):
        with patch.object(r, 'assert_claude_auth', side_effect=r.ReviewError('login unavailable')):
            self.command('step', failed=True)
        saved = r.read_json(self.run / 'state.json')
        self.assertEqual((saved['status'], saved['agent_selections']), ('ready', {'sol': 1}))
        failed = self.run / 'calls/001-repair/stderr.log'
        original = failed.read_bytes()
        failed.write_text('Error: usage limit reached\n')
        with patch.object(r, 'execute_process') as execute:
            self.command('step', failed=True)
        execute.assert_not_called()
        failed.write_bytes(original)
        with patch.object(r, 'execute_process', side_effect=r.ProviderCallError('quota exceeded')) as execute:
            self.command('step', failed=True)
            # An ordinary step on a non-ready run returns status without dispatch.
            self.assertEqual(json.loads(self.command('step'))['status'], 'interrupted')
        execute.assert_called_once()
        self.assertEqual(r.read_json(self.run / 'state.json')['status'], 'interrupted')

    def test_only_a_standalone_capacity_error_qualifies(self):
        call = self.run / 'calls'
        (call / 'stderr.log').touch()
        for event, expected in [
                ({'type': 'error', 'message': 'model_not_found'}, True),
                ({'type': 'turn.failed', 'message': 'quota exceeded'}, False),
                ({'type': 'error', 'message': 'rate_limit', 'thread_id': 'active'}, False),
                ({'type': 'error', 'message': 'permission denied'}, False)]:
            (call / 'stdout.log').write_text(json.dumps(event))
            self.assertEqual(r.writer_capacity_rejection(call), expected)

    def test_writer_backup_opt_out_and_primary_routing(self):
        for reviewer, writer, settings in (('claude', 'gpt-6.2-sol', {'fallbacks': []}),
                                           ('codex', 'gpt-6.2-sol', {}), ('claude', 'claude-opus-5-5', {})):
            self.args.reviewer_provider = reviewer
            self.args.implementer_model = writer
            r.RUNTIME_CONFIG.write_text(r.dumps({'skills': {'review-implementation': {'implementer': settings}}}))
            _, state = r.initialize(self.args)
            self.assertEqual(state['agent_fallbacks']['implementer'], [])
        for candidates in ([self.backup, self.backup], [{**self.backup, 'model': 'gpt-other'}],
                           [{**self.backup, 'effort': 'ultra'}], [{**self.backup, 'provider': 'codex'}]):
            with self.assertRaises(r.ReviewError):
                r.validate_fallbacks('implementer', candidates)
