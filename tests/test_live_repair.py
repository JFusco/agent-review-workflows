"""Drive the real CLI completion boundary with disposable, synthetic reviews."""
import json
import os
import subprocess
import sys
import unittest
from unittest.mock import patch

from test_mechanics import MechanicsFixture, fixtures, r


CALLER = r"""
log=$1
shift
event=$("$@" --live-repair-fd 3 3>&1 >"$log" 2>&1) || exit "$?"
if [ "$event" = '{"version":1,"event":"reviewed_repair"}' ]; then
  printf '%s\n' "$event"
fi
"""


class LiveRepairTests(MechanicsFixture, unittest.TestCase):
    def setUp(self):
        isolated = patch.dict(os.environ, {'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'})
        isolated.start()
        self.addCleanup(isolated.stop)
        super().setUp()

    def accept(self, data):
        r.accept(self.run, self.state, data,
                 {**r.agent_candidate(self.state, r.role(self.state)), 'observed': {'source': 'fixture'}})

    def rechecked(self, *, edit='calculator.py', evidence=None, passed=True):
        if edit == 'calculator.py':
            r.perform_checks(self.run, self.state)
            self.assertNotEqual(self.state['checks'][0]['exit_code'], 0)
        else:
            self.use_passing_check()
        self.to_repair()
        if edit:
            file = self.project / edit
            file.write_text(file.read_text().replace('(len(values) + 1)', 'len(values)') + '\n')
        self.accept(self.repair_response())
        self.assertTrue(r.checks_pass(self.state))
        check = self.state['checks'][0]['id']
        response = self.response()
        response['findings'][0].update(verification_status='PASSED' if passed else 'FAILED',
                                       verification_evidence=evidence or [check],
                                       rationale='Independent fixture recheck.')
        self.accept(response)
        self.assertEqual(self.state['stage'], 'finalize' if passed else 'recheck')

    def live(self, action='run', *, cwd=None, exit_code=0):
        # Only descriptor 3 remains connected to the caller. Both logs go elsewhere.
        log = self.root / 'ordinary.log'
        result = subprocess.run(
            ['/bin/sh', '-c', CALLER, 'review', str(log), sys.executable, r.__file__, action, str(self.run)],
            cwd=cwd or self.project, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, exit_code, log.read_text())
        self.assertNotIn('Private draft candidate', log.read_text())
        self.assertNotIn('reviewed_repair', log.read_text())
        self.assertEqual(result.stderr, b'')
        return result.stdout

    def test_redirected_completion_emits_one_live_event_without_replay(self):
        self.rechecked()
        event = self.live()
        self.assertEqual(len(event.splitlines()), 1)
        self.assertEqual(json.loads(event), {'version': 1, 'event': 'reviewed_repair'})
        self.assertEqual(r.read_json(self.run / 'state.json')['status'], 'complete')
        self.assertEqual(self.live(), b'')
        self.assertEqual(self.live('step'), b'')
        self.assertNotIn('reviewed_repair', self.cli('status'))
        for path in self.run.rglob('*'):
            if path.is_file():
                self.assertNotIn(b'reviewed_repair', path.read_bytes())

    def test_source_only_recheck_is_silent(self):
        self.rechecked(evidence=['SOURCE:calculator.py'])
        self.assertEqual(self.live('step'), b'')

    def test_unresolved_finding_is_silent(self):
        self.rechecked(passed=False)
        self.assertEqual(self.state['status'], 'unresolved')
        self.assertEqual(self.live(), b'')

    def test_check_cited_only_by_another_finding_is_silent(self):
        r.perform_checks(self.run, self.state)
        self.accept(self.response([fixtures.finding(), {**fixtures.finding(), 'id': 'FIND-002',
                                                        'location': 'test_calculator.py'}]))
        verdict = self.response()
        for item in verdict['findings']:
            item.update(disposition='ACCEPTED', rationale='Fixture decision.')
        self.accept(verdict)
        file = self.project / 'calculator.py'
        file.write_text(file.read_text().replace('(len(values) + 1)', 'len(values)'))
        self.accept(self.repair_response())
        checked = self.response()
        for item, ref in zip(checked['findings'], ['SOURCE:calculator.py', self.state['checks'][0]['id']]):
            item.update(verification_status='PASSED', verification_evidence=[ref], rationale='Fixture recheck.')
        self.accept(checked)
        self.assertEqual(self.live(), b'')

    def test_fresh_uncited_rerun_cannot_stand_in_for_independent_recheck(self):
        self.rechecked()
        self.assertEqual(self.live('rerun-checks'), b'')
        self.assertEqual(r.read_json(self.run / 'state.json')['status'], 'complete')

    def test_mismatched_reviewer_is_silent(self):
        self.rechecked()
        self.state['ledger'][-1]['agent']['model'] = 'unrelated'
        r.save(self.run, self.state)
        self.assertEqual(self.live(), b'')

    def test_missing_or_malformed_change_evidence_is_silent(self):
        self.rechecked()
        self.state['ledger'][-2]['changed_finding_ids'] = self.state['findings'][0]['id']
        r.save(self.run, self.state)
        self.assertEqual(self.live(), b'')

    def test_edit_outside_accepted_finding_is_silent(self):
        self.rechecked(edit='test_calculator.py')
        self.assertEqual(self.live(), b'')

    def test_unchanged_repair_is_silent(self):
        self.rechecked(edit=None)
        self.assertEqual(self.live(), b'')

    def test_separate_clean_review_cannot_claim_a_repair(self):
        self.use_passing_check()
        self.accept(self.response([]))
        self.assertEqual(self.live(), b'')

    def test_stale_checkout_is_silent(self):
        self.rechecked()
        (self.project / 'calculator.py').write_text('changed after review')
        self.assertEqual(self.live(exit_code=2), b'')

    def test_other_checkout_cannot_receive_event(self):
        self.rechecked()
        self.assertEqual(self.live(cwd=self.root), b'')

    def test_log_file_is_not_a_live_pipe(self):
        self.rechecked()
        path = self.root / 'not-a-pipe'
        with path.open('wb') as file:
            result = subprocess.run(
                [sys.executable, r.__file__, 'run', str(self.run), '--live-repair-fd', str(file.fileno())],
                cwd=self.project, pass_fds=(file.fileno(),), capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(path.read_bytes(), b'')
        self.assertIn(b'Live repair signal unavailable', result.stderr)
        self.assertEqual(self.live(), b'')

    def test_closed_reader_does_not_fail_review_or_allow_replay(self):
        self.rechecked()
        reader, writer = os.pipe()
        os.close(reader)
        with os.fdopen(writer, 'wb'):
            result = subprocess.run(
                [sys.executable, r.__file__, 'step', str(self.run), '--live-repair-fd', str(writer)],
                cwd=self.project, pass_fds=(writer,), capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0)
        self.assertIn(b'Live repair signal unavailable', result.stderr)
        self.assertEqual(r.read_json(self.run / 'state.json')['status'], 'complete')
        self.assertEqual(self.live(), b'')
