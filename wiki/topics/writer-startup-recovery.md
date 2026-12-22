# Writer startup recovery

Issue [86](https://github.com/JFusco/agent-review-workflows/issues/86) separates
a recognized pre-model Codex startup failure from uncertain implementation work.
`recover-startup` restores readiness only with an unchanged full inventory,
HEAD/index, target, original repair lock and check context, matching original
call/transport, no response and a stopped owned group. A CLI-created empty regular final-message file is retained and hashed with the other receipts. It retains failed receipts
and records recovery without consuming an actual repair pass. Generic failures,
partial writes and interrupted model work still use reconciliation.

[Issue #142](https://github.com/JFusco/agent-review-workflows/issues/142)
separates a verified capacity rejection before session creation from a repair
that may have started. Only ordinary sandbox dispatch can make the
[recorded switch to Opus](../journal/2026-12-22-opus-repair-fallback.md).
It reuses the startup proof and checks the original frozen profiles before
the backup receives the same repair lock. See the
[repair fallback procedure](../../references/cli.md#repair-fallback).

An explicitly approved `step --codex-repair-only` permits one first locked writer
with the existing project-only command sandbox and denied execution-tool network.
It retains all post-write scope guards. Acceptance saves the new target and one
repair pass, then stops at blocked recheck. Sandbox `retry` runs post-repair checks;
the independent reviewer still verifies the repair. The launcher cannot run
configured checks, select fallback, re-prompt or advance another provider stage.

The source of truth for exact commands and prerequisites is
[the shared CLI procedure](../../references/cli.md#repair-startup-recovery-and-guarded-writer-launch).
Controlled-child regressions establish deterministic boundaries; provider
execution is recorded separately in [validation](../../VALIDATION.md).
