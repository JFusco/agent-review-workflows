---
status: "implemented"
executed: true
evidence: ["scripts/review_cli.py, tests/test_plan_research.py, tests/test_review_cli.py"]
source_tool: "codex"
source: "Codex chat 01a2371f-2cb4-7722-b2c8-c7a3286e48ac"
topics: ["review-agent-profiles"]
digest: "3acbcc05590c6b926df6326bde188c264727a3d4f64aa1e6b40013eedc0be293"
---

# Fix primary reviewer routing for issue #122

## Verified behavior

I reproduced [issue #122](https://github.com/JFusco/agent-review-workflows/issues/122) on `main` at `53ff577`. Running `start plan --reviewer-model gpt-6.2-sol --reviewer-effort high` returned `ready` and froze the reviewer as `claude / gpt-6.2-sol / high`. The reproduction stopped at run creation without a provider call. Five existing profile, fallback, and host-guard tests passed on that revision.

The defect is in profile resolution. Startup hard-codes the primary reviewer to Claude, the argument parser restricts reviewer effort to Claude’s vocabulary, and startup resolves both executables unconditionally. Review and recheck already dispatch through the selected candidate, including an existing read-only Codex path. [Profile resolution and initialization](https://github.com/JFusco/agent-review-workflows/blob/53ff577/scripts/review_cli.py#L2584-L2597) · [CLI arguments](https://github.com/JFusco/agent-review-workflows/blob/53ff577/scripts/review_cli.py#L3283-L3285) · [Reviewer dispatch](https://github.com/JFusco/agent-review-workflows/blob/53ff577/scripts/review_cli.py#L2383-L2417)

## Implementation

1. **Expose reviewer selection in plan, implementation, and diff.** Add `start --reviewer-provider {claude,codex}` and optional `skills.<skill>.reviewer.provider` in `runtime.local.json`. Resolve each explicit field from the CLI first, then the skill profile. When neither source specifies a provider, infer Codex from `gpt-` and Claude from `claude-`. Preserve Claude as the default for an unqualified model alias, and allow an explicit provider to route an alias. Reject an explicit provider that conflicts with a recognized model family.

2. **Apply provider-specific defaults and validation before creating artifacts.** Keep `claude-opus-5-5 / high` for the default reviewer. Use `gpt-6.2-astra / high` when Codex is selected without a configured model or effort. This interprets “Astra high” as the Astra version already used by the repository’s plan researcher. Validate the resolved effort against the selected provider in both CLI and configuration paths. Apply the same family and effort checks to new reviewer fallback entries. Keep the existing per-skill ordered fallback list, built-in fallback, empty-list override, and exact-primary deduplication. Model availability remains a provider-runtime check.

3. **Freeze routing once and dispatch from the saved state.** Use the existing provider, profile, and fallback snapshots for status, packets, handoffs, and subsequent stages. Resolve executables only for providers reachable through a frozen primary or fallback across all roles. A Codex-only run must start with Claude absent and reach review and recheck without a Claude authentication call. Reuse the existing fresh, read-only reviewer dispatch and provider-specific host guards. Apply model-family inference and mismatch rejection only at new-run creation. A previously frozen `claude / gpt-6.2-sol` run must retain its recorded route, and supported runs without a provider snapshot must retain their historical defaults.

## Tests and delivery

- Add synthetic CLI fixtures for the exact issue command, provider-only Astra high, unchanged Claude defaults, explicit aliases, CLI-over-profile precedence, and conflicting provider/model or effort settings. Assert invalid configurations leave the runs directory uncreated.
- Exercise a plan through research, initial review, adjudication, and recheck with fixture providers. Assert the reviewer uses Codex read-only arguments and fresh sessions, and make any Claude lookup, authentication check, or launch fail the test. Cover both `fallbacks: []` and an eligible failure that selects a second Codex candidate and retains it for recheck.
- Cover implementation review and recheck, diff review, and a mixed-provider profile with a Claude writer. Verify the saved route survives configuration edits and reloads, including legacy snapshots. Check the original snapshot, status, packet, handoff, and call receipts against the expected provider.
- Update the affected skill instructions, CLI examples, validation record, and repository wiki. Implement in a clean issue worktree to preserve the existing Graphify edits. Run `pnpm run verify:ci` and deliver a PR referencing #122 with the reproduction and fixture results.
