# Validation record

## Six-skill review evidence (2026-12-28)

The untouched baseline at `a4f8e00` passed 292 Python tests and 23 tooling
tests. Local comparisons used Python 3.13.3, jsonschema 4.26.0, Git 2.39.5,
Node 24.14.0 and pnpm 11.1.1. The external fixture used an isolated Git project,
stub CLIs and simulated hosted results. A 20-file clean implementation run
dropped from 318 to 46 Git processes after initialization, with 84 to 2 during
dispatch preparation. Plan preparation validated the accepted brief once,
down from ten times. The mixed-path diff remained byte-identical.

Both altered finding summaries changed from PASS to BLOCKED. Initial
implementation and diff schemas rejected all eight premature field combinations.
A 500,000-byte log moved inline, and the 2,200,000-byte log fit a file bundle.
The byte ceiling and independent freshness checks remain in force. A frozen
baseline writer startup failure and a pending pre-session switch resumed under
the candidate without editing prior call evidence.

These checks cover helper behavior. The requested independent reviews use
separate live sessions. See [issue 164](https://github.com/JFusco/agent-review-workflows/issues/164)
and its PR for paired timings, run settings and final verification. No provider
quality, production performance or billing improvement was measured.

## Primary reviewer routing (2026-12-02)

Synthetic fixtures for [#122](https://github.com/JFusco/agent-review-workflows/issues/122) exercise Codex-only plan review through recheck, including capacity fallback, with Claude unavailable. Implementation and diff fixtures cover provider selection, settings precedence, failure before run creation, and saved routing. These checks use fixture responses.

## Restricted Claude bundle access (2026-11-04)

Issue [#92](https://github.com/JFusco/agent-review-workflows/issues/92)
corrects the working directory for Claude file-bundle calls. A controlled child
reproduces denial of the external bundle under the old project directory and
reads every indexed part under the owned call directory. Routing tests cover
the UTF-8 byte threshold, inline calls, recheck, Codex stages, and research.
Canonical evidence validation and restricted CLI flags remain unchanged.

This is deterministic transport evidence, not proof of model reading or review
quality. The Office call that could not read evidence remains preserved; its
continuation with the installed helper is separate live evidence.

## Guarded researcher launch recovery (2026-11-04)

Issue [#89](https://github.com/JFusco/agent-review-workflows/issues/89) adds
`step --codex-research-only`. Ten focused tests passed using temporary Git
projects, controlled subprocess failures and synthetic research/review responses.
They cover preserved startup receipts and normal reviewer continuation, one
attempt with the frozen researcher and original named permission profile,
rejection of other modes/stages and malformed contracts, stale source/drafts,
changed/missing/symlinked permission roots, invalid profiles, active process
groups, duplicate acceptance, and no correction/fallback on failed attempts.

The existing sandbox-permission probe remains part of the full suite: scratch
and Brain usage metadata are writable; project, Brain knowledge, canonical
artifacts, executor and unrelated temporary paths are denied. No new model
permissions, schema migration or researcher fallback are introduced. The existing
review-only guard continues to reject research.

These tests establish local contracts, not provider availability or independent
model-effort/permission attestation. The actual Office review's original startup
failure and run remain preserved; its authorized continuation with the shipped
helper is separate live evidence, not a condition disguised as a fixture pass.

## Guarded repair startup recovery (2026-11-04)

Issue [#86](https://github.com/JFusco/agent-review-workflows/issues/86) adds
`recover-startup` and `step --codex-repair-only`. Twelve focused public-command
tests use temporary Git projects and controlled children, covering unchanged
startup-only recovery, original receipts and repair lock, HEAD/index/file drift,
malformed and ambiguous evidence, active groups, scope denial, no fallback or
re-prompt, and post-repair checks deferred to sandbox continuation. Initial
nonzero checks remain repair evidence; passing current checks are still required
before completion.

A harmless actual writer trial ran from the managed conversation in disposable
run `0fa9d47e-6a4e-431b-989f-84a1750c8094`, under
`/private/tmp/review-writer-recovery-no5Rij/canary-runs/`. Its initial review and
adjudication are explicitly synthetic setup. Call `001-repair` retained the exact
nested app-server startup failure. Strict recovery restored the same locked
target without a dispatch or repair pass. An explicitly approved host launcher
then ran call `002-repair`, requesting Sol 6.1/xhigh with the existing project-only
workspace-write command sandbox, denied execution-tool network and no prompts.
Only `value.py` changed. The launcher accepted one repair and stopped at blocked
recheck without running configured checks or another provider.

Sandbox `retry` ran both existing arithmetic tests successfully. An actual
Opus 5.5/xhigh recheck independently passed the repair with no new findings;
local finalization completed the run. The native CLI command events record
`PermissionError: [Errno 1] Operation not permitted` for an outside-project write
and a connection to `127.0.0.1:9`; caller readback confirms the probe file is absent.
`/private/tmp/review-writer-recovery-no5Rij/canary-observation.json` retains these
events and exact helper hash. Opus's evidence catalog did not expose those probe
events, so its independent verification establishes the arithmetic fix and tests;
the caller's native-output readback establishes the probe observations. Requested
model/effort and sandbox flags are not independent provider attestation.

The canary exercised launch/recovery before additional malformed-path guards
were added for missing call identities and symlinked recovery receipts; these
denials are covered by controlled tests. No ASTRAL source, original run, fixture,
service, credential or account was used. The nested launcher environment itself
remains unchanged. Existing review artifacts are preserved without migration.

## Codex guarded launcher recovery (2026-11-04)

Issue [#83](https://github.com/JFusco/agent-review-workflows/issues/83) reproduced
the exact in-process app-server `Operation not permitted` startup failure in the
managed invoking sandbox with app-bundled `codex-cli 0.163.0-alpha.11`. The denied
operation remains unknown. The nested context itself is not repaired.

From that same managed conversation, an explicitly approved tool invocation of
`step RUN --codex-read-only` completed one Astra/max adjudication using the same
binary and frozen target. The outer CLI launcher ran with approved host access;
model execution remained sandboxed. This establishes the explicit recovery route,
not general nested-launch compatibility or a host-only smoke test.

Disposable run: `3546ab44-7bcd-4dd6-b6f0-2c92619ad574`, under
`$TMPDIR/codex-launch-83-31yzwou3/runs/`. Call `001-adjudicate` is the retained
failed nested attempt; `002-adjudicate` contains the boundary receipt, exact argv,
tool output and accepted response. Session `01a1a687-9af2-78f3-a80d-a7e40e629e74`
records `gpt-6-astra`, effort `max`, sandbox `read-only`, approval policy `never`.
The invocation also disables agents and execution-tool networking. Actual model
commands read `value.py` and received permission errors creating a project file,
creating `/tmp/codex-launch-83-denied.txt`, and connecting to `127.0.0.1:9`.
Neither probe file exists. Source, prior check receipts and synthetic reviewer
artifact hashes remained unchanged. No fallback or writer ran.

The preceding reviewer artifact was explicitly synthetic fixture setup, and its
check was `/usr/bin/true`; this canary proves launcher recovery and tool boundaries,
not a two-provider code review or production correctness. ASTRAL was not resumed.
Eleven focused public-command regression tests passed using controlled local
children, covering exact diagnostics, immutable receipts, recovery, stale targets,
active process groups, malformed checks and rejected stages, one attempt, and
no correction/fallback/local tail. Those tests are not provider evidence.
The independent Opus review identified that the original forbidden-stage test
used invalid diff stages and stopped at protocol validation. The corrected test
uses valid implementation repair/finalization and plan research states, asserts
the launch guard's own rejection, and rejects mutations that allow each stage.

## Historical complete-cycle validation (2026-09-28)

Executed 2026-09-28 using disposable, credential-free Python fixture projects. These results establish local workflow behavior and live provider CLI execution, not production verification.

## Default-profile configuration

| Role | Requested configuration | Observed evidence |
| --- | --- | --- |
| Orchestrator and plan refiner | Astra 6 Max | Codex session records confirm `gpt-6-astra`, `max`, read-only sandbox, and no approval prompts on initial and resumed turns. |
| Reviewer | Opus 5.5 High | Claude `modelUsage` identifies `claude-opus-5-5`; every initial/resumed invocation explicitly requests `--effort high`. The CLI result does not independently report effort. |
| Implementation writer | Sol 6 XHigh | Codex session records confirm `gpt-6-sol`, `xhigh`; the older response was read-only, and repair used an explicit writable project root with execution network access disabled. |

Claude Code version: **2.1.283**. The working Codex runtime is the app-bundled **0.158.0-alpha.2**. PATH Codex **0.153.4** rejected Sol 6 for the current ChatGPT account. These live trials used the newer executable through installation-local configuration and the built-in model profile; they did not change the user's PATH or global Codex settings. Astra also executed successfully through 0.153.4 during the plan trial.

CLI configuration records are observations from the local runtime, not independent provider attestation of internal reasoning.

## Local validation

### Adversarial mechanics repairs (2026-10-04)

Implementation run `c8622599-17f3-4acc-8e56-c079da647e65` accepted FIND-001
through FIND-004. Four new temporary-repository/mocked-boundary regressions
reproduced the defects before repair and pass after correction: exact current
receipt membership among same-ID history; HEAD/status drift versus a stable
identity mismatch; independent required-check reread exits with usable pending
output; and invalid saved profiles rejected by ordinary run/step before state or
artifact mutation. The valid-profile control still completes locally without
provider or auth calls.

The writer's gate and the runner's fresh CHECK-1-1 passed Python/JavaScript lint,
**142 Python tests**, and **17 tooling tests**, then exited **2** because the
wiki graph was stale after maintained documentation edits. The graph was outside
that repair lock. Opus independently confirmed every code correction and found
no new defects, but marked all four acceptance checks **BLOCKED** because each
also requires the full gate to pass. The saved cycle remains **unresolved**;
its failure receipts and finding statuses are preserved without migration or
writer replay.

The invoking agent regenerated the wiki graph and Graphify 0.9.36 map after the
cycle stopped. Fresh review and delivery verification against that corrected
checkout are recorded separately in [PR #63](https://github.com/JFusco/agent-review-workflows/pull/63).
The review CLI invocations requested Opus 5.5/high, Astra 6/max, and Sol
6.1/xhigh. Claude modelUsage identifies Opus 5.5; Codex results do not expose
independent model/effort observations. These branch review judgments are distinct
from fixture checks and do not establish provider latency, billed savings,
hosted readiness, or production behavior.

### Deterministic review mechanics (2026-10-04)

Issue [#62](https://github.com/JFusco/agent-review-workflows/issues/62) adds local
implementation finalization for state version 3, `delivery-evidence`, and
`compare-runs`. Twenty-eight new temporary-Git/mocked-boundary tests cover the
compatibility matrix, one/two/four provider-stage paths, ordinary and guarded
entry points, external submission, check-only recovery, canonical findings,
local provenance, orphan and derived-view failures, blocked post-repair checks
and retry without writer replay, completed target eligibility, historical view
regeneration, delivery condition mappings and rereads, exact-input comparison,
accepted provenance, failed launch attempts, individual usage accounting, and
changing local/hosted observations. Existing version-2 regression fixtures retain
their coordinator contract explicitly.

`pnpm run verify:ci` passes Python/JavaScript lint, **138 Python tests**, **17
tooling tests**, and wiki integrity. The Graphify 0.9.36 map was refreshed using
local AST extraction and deterministic community naming, without model calls.
The independently reviewed specification is archived with the wiki journal and
updated implementation, delivery, and evaluation topics.

This is deterministic fixture evidence. No provider-backed performance trial,
production verification, live hosted readiness assessment, or billed savings
was measured. The fixtures prove removal of one finalization provider stage,
not a measured reduction in runtime or cost. No Jev dependency or experiment was
added. Semantic coverage and quality still require the invoking model's
assessment against actual requirements and maintainer expectations.

### Deterministic plan protocol (2026-09-30)

Issue [#33](https://github.com/JFusco/agent-review-workflows/issues/33) adds
`plan_protocol_version: 2` for new plan runs. Eighteen disposable fixture tests
cover stage-specific schemas and ownership, helper-assigned IDs, canonical
normalization, two/three/five-call paths, new gaps, pending user decisions,
external submissions, stale evidence, immutable definitions, read-only guards,
two-refinement enforcement, interrupted checkpoints and derived views, replay,
accepted-artifact rendering, unsupported versions, and legacy paused-stage resumption. Existing
single-stage dispatch coverage now includes protocol-2 plans.

These tests use synthetic responses and local temporary repositories. No provider
was invoked for this change, and no comparative model quality, observed reasoning
effort, production behavior, token savings, or measured latency improvement is
claimed. The existing Opus 5.5 High and Astra Max defaults remain unchanged.

The earlier validation records below describe their own execution dates and
protocols; their live trials do not validate this new response contract.

### Initial local validation (2026-09-28)

- **33 tests passed**, covering strict schema handling, duplicates, stale targets and context revisions, rejected findings, evidence references, required check gates, plan-only behavior, initial/resumed model settings, scope protection, interrupted persistence, reconciliation, process groups, inherited locks, and symlink installation.
- Both skills passed the official `skill-creator` frontmatter and scaffold validator.
- Independent read-only helper review found concrete completion and recovery gaps. The fixes received regression tests; the reviewer confirmed the reported gaps addressed, including surviving child processes.

### Single-stage handoff skill (2026-09-29)

Issue [#27](https://github.com/JFusco/agent-review-workflows/issues/27) adds
`review-handoff` around the existing `status` and `step` commands. No provider
invocation or runtime protocol was added. The skill-creator validator passes.
Three command-level fixture tests cover single-stage dispatch for plan and both
implementation evidence versions, frozen reviewer settings and canonical packet
delivery, non-ready states without dispatch or recovery, and stale-target
rejection before dispatch. Installer tests cover all three skills, shared
reference resolution, repeated installation, configuration preservation, and
conflict preflight before any link is created.

Authoring walkthroughs checked the following requests against the skill's
description and instructions. These are static checks, not observed model
activation or live-provider evidence:

| Request | Defined behavior |
| --- | --- |
| “Use $review-handoff for this run directory.” | Inspect status, dispatch one authorized ready stage, report status and handoff. |
| “Send this review run to the next agent.” | Apply the same one-stage workflow. |
| “Hand off the review,” without a known run | Ask for the run; never infer the latest run. |
| “Write a project handoff for my teammate.” | Outside this skill's review-run boundary. |
| A blocked run, or an implementation repair during Plan mode | Report the blocker without dispatch or automatic recovery. |

Existing tests continue to establish repair-lock, scope, malformed-response,
revision, and independent-recheck boundaries. No new provider-backed trial or
production verification is claimed for this skill.

### Configurable-profile extension

Issue [#7](https://github.com/JFusco/agent-review-workflows/issues/7) added installation-local per-skill profiles and explicit per-run overrides. The expanded 49-test Python suite deterministically covers defaults, precedence, profile freezing, malformed configuration, provider and write boundaries, exact external-coordinator attestation, version-1 compatibility, and installer preservation. No provider-backed trial of custom profiles was run; that behavior remains fixture evidence.

### Evidence-complete implementation review

Issue [#9](https://github.com/JFusco/agent-review-workflows/issues/9) makes the
review input and decision boundary explicit for newly started implementation
runs. The expanded 58-test Python suite verifies mandatory local bases and
check commands, pre-artifact rejection, tracked and scoped-untracked diff capture,
deletions, unrelated-change exclusion, complete reviewer packets, located
findings, immutable finding definitions, advisory role assessments,
coordinator-only adjudication, recheck-only verification, and legacy
compatibility.

This extension uses credential-free temporary Git repositories and local check
commands. No provider-backed trial was run for that extension at the time; the
earlier live trials below establish built-in role and permission behavior, not
the issue #9 evidence contract.

### Five-call implementation protocol

Issue [#21](https://github.com/JFusco/agent-review-workflows/issues/21) introduces
implementation evidence version 2. The 71-test Python suite uses temporary Git
repositories to cover direct review-to-adjudication routing, the five-stage
successful ledger, the adjudication repair lock, scope and artifact tampering,
one repair and recheck, unresolved findings, check-only recovery, and version-1
advisory continuation. The handoff displays the current scoped diff. These are
deterministic fixture results, distinct from the branch trials below.

### Issue #21 live branch trials

Two provider-backed runs reviewed `codex/21-collapse-implementation-review`
against the frozen local `main` base with `pnpm run verify:ci` as the check and
Opus 5.5 High, Astra 6 Max, and Sol 6 XHigh as the requested profile. The
recorded CLI calls used those models; Claude's output did not independently
attest its requested effort.

- Run `632a4901-30d4-4e45-a0ed-29a04f2673b2` reached review, adjudication,
  repair, and recheck, then ended `unresolved` without another repair or Astra
  call. Opus found a missing version-1 regression; Astra accepted it and added
  the cited-check-receipt recovery defect. Sol repaired both within the lock.
  The fresh check passed 71 Python and 17 tooling tests, and Opus marked both
  accepted findings PASSED but found the stale 69-test validation count.
- Run `ae875591-5c8e-47a1-8285-d47787aec614` reviewed that target, then
  completed the five-stage ledger: review, adjudication with a saved repair
  lock, one Sol repair of the validation count, independent Opus PASS, and
  Astra finalization. Its fresh post-repair `pnpm run verify:ci` receipt passed
  71 Python tests, 17 tooling tests, and wiki integrity. The lock and scoped
  diff are visible in that run's `handoff.md`.

These are local branch/provider results, not production verification. The
first two Opus attempts could not authenticate inside the filesystem sandbox;
the CLI sign-in succeeded and the live calls ran with host credential access.
No model fallback was used. Sol's sandbox also needed a writable temporary
directory for a full gate run; the passing receipts are from completed runs,
not the earlier environment failures.

## Earlier live trials

| Workflow | Result | Evidence |
| --- | --- | --- |
| Implementation | Completed in one repair pass. Opus identified the incorrect divisor; Sol changed one line; two unittest cases passed; Opus independently marked the finding passed; Astra finalized without changing the reviewed finding. | [Final result](validation/implementation/final.md), [handoff](validation/implementation/handoff.md) |
| Plan | Completed in one refinement pass. Opus identified four issues in a deliberately overcomplicated plan. Astra produced a direct scoped plan. Opus verified all four plan corrections. Astra returned the reviewed plan verbatim. Project files remained unchanged. | [Final plan](validation/plan/final.md), [handoff](validation/plan/handoff.md) |

Each earlier successful trial has seven accepted handoff artifacts. Each used eight provider calls because one read-only output was rejected and retried after a focused correction. The implementation finalizer initially paraphrased reviewed finding text; finalization now explicitly preserves the entire array. The plan reviewer initially decorated evidence identifiers with prose; the provider schema now enumerates the exact valid references. Neither rejected output advanced the workflow.

Earlier trial failures also informed narrow fixes: provider-facing schemas omit the locally validated dialect URI because Claude did not register it; plan acceptance criteria explicitly assess the document instead of requiring its future code changes to have happened. A prior plan attempt stopped at the two-pass limit rather than implementing code to satisfy that mistaken criterion. No unavailable model was substituted.

## Ordinary-prompt comparison

A separate fresh Astra 6 Max invocation received the same raw requirements, overcomplicated plan and source files, with an ordinary request to review and refine the plan. It also produced a correct scoped correction and preserved the empty-input exception. Its plan proposed three additional test cases; the review workflow retained the existing sufficient tests and made additions optional.

This one small fixture does **not** establish a general quality advantage for the multi-agent workflow. The observed benefit is independent critique, recorded dispositions, revision binding and explicit verification. The ordinary prompt required one model call; the completed review cycle required eight during validation. [Baseline output](validation/baseline/call/answer.md).

## Evidence and limits

[Machine-readable results](validation/summary.json) retain call counts, observed local session configuration, provider elapsed time and actual check output. `validation/` contains ignored local copies of native prompts, outputs, process receipts, original targets, handoffs and immutable revisions. [The manifest](validation/manifest.json) records their file hashes. Invocation paths intentionally retain the original temporary locations; these are evidence archives, not relocated resumable runs.

The installed helper also supports using a conversation whose model and effort exactly match the frozen coordinator profile. Local tests cover yielding the external request and rejecting a mismatched submission; the provider-backed submit path was not exercised. Live trials used CLI Astra. Linux portability, large repositories, other programming languages, future CLI releases and production systems were not exercised. Parser tests establish covered rejection cases, not perfect handling of every possible malformed output.

## Sol 6.1 new-run default (2026-09-29)

Issue [#30](https://github.com/JFusco/agent-review-workflows/issues/30) changes
only the built-in implementer for new implementation runs to `gpt-6.1-sol` /
`xhigh`. Astra remains `gpt-6-astra` / `max`, and Opus remains
`claude-opus-5-5` / `high`. The [official model documentation](https://developers.openai.com/api/docs/models/gpt-6.1-sol)
lists `xhigh` support; it does not establish availability through any particular
CLI or account.

`pnpm run verify:ci` passed locally: Python and JavaScript lint, **78 Python
tests**, **17 tooling tests**, and wiki integrity. Focused regression coverage
establishes the exact new profile in saved state and original snapshots, frozen
initial/resumed implementer arguments, existing version-2 Sol 6 compatibility,
unchanged version-1 pins despite new-default edits, per-field override
precedence, and unchanged plan-review defaults. The existing suite continues to
cover scope, permission, freshness, interrupted recovery, repair locks, and
independent recheck. Graphify 0.9.36 refreshed the code map without model calls;
the wiki graph was rebuilt and checked.

These results are deterministic local configuration and compatibility evidence.
No paid or provider-backed Sol 6.1 trial was run. The historical Sol 6 trial
records above are preserved and do not establish Sol 6.1 provider execution or
repair quality. Unsupported selections still stop at the provider boundary
without fallback; existing runs retain their profiles and artifacts.

## Recorded fallback and longer timeout fixtures (2026-10-26)

Issue #64 adds deterministic coverage for the 1800-second default, frozen
provider/model/effort candidates, finite exhaustion, fresh sessions, recorded
selection, host reviewer-only routing, malformed configuration, capacity error
classification, stale targets, invalid responses, and interrupted writers.
These tests do not invoke a paid provider or establish fallback model
availability, live-provider quality, or production acceptance.
