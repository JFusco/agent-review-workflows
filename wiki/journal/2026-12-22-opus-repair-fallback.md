---
topics: [review-agent-profiles, writer-startup-recovery]
plans: [2026-12-22-add-a-pre-work-opus-repair-fallback-542ebb9895.md]
issues: ['https://github.com/jfusco/agent-review-workflows/issues/142']
issue: 'https://github.com/jfusco/agent-review-workflows/issues/142'
---
# Opus backup for a rejected Sol launch

[Issue #142](https://github.com/JFusco/agent-review-workflows/issues/142)
adds Claude Opus 5.6 High to the default Sol 6.2 XHigh repair profile.
A capacity error alone cannot rule out partial work. The helper requires a
standalone rejection before a session, complete startup evidence, a stopped
process, unchanged project state and the original adjudication lock.

The switch is recorded before Claude login. The helper revalidates the proof
before granting scoped edit access, including after a login pause. An uncertain
exit or failed backup stops the repair. Guarded launches still make one attempt.
Saved runs retain their original lists.

[Controlled local children](../../tests/test_repair_launch.py) exercise the
transition, file permissions requested, evidence changes and interrupted
attempts. Provider availability and live behavior remain untested.
