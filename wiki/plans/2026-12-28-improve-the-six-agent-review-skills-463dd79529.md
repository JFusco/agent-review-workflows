---
status: "implemented"
executed: true
evidence: ["Review helper, six skill entrypoints, references and regression fixtures in issue 164"]
source_tool: "codex"
source: "Issue 164 independently reviewed plan"
topics: ["review-suite-evaluation", "review-delivery"]
digest: "463dd795290a8ff41bcc5f8c59172c2c4c06f0ce09a9d739fbc841115d62ccac"
---

# Improve the six agent review skills

## Scope and release requirements

- [ ] Extend the existing six skills, shared Python helper, stage-derived schemas, references and regression fixtures in `JFusco/agent-review-workflows`. Add no runtime dependency, provider, review stage or permanent performance tracing.
- [ ] Preserve the configured roles, model and effort selection, frozen fallback candidates, independent sessions, immutable evidence, stable finding IDs, target fingerprints, revision checks, project locks, permissions and bounded passes. Retain read-only reviewers, one authorized implementation writer and the existing recovery exceptions.
- [ ] Complete `$review-plan` before implementation. Capture the untouched baseline before changing maintained files. Run `$review-implementation` on the complete candidate before publishing the final comparison in one PR. Keep comparison trials deterministic and free of paid provider calls.

| Skill | Required outcome |
| --- | --- |
| `review-plan` | Literal scoped paths, one consistent preparation snapshot, required cited research, complete-plan assessment, unchanged sound plans and at most two refinements. |
| `review-implementation` | Precise initial responses, verifiable current check receipts, evidence-backed repair decisions, one repair, independent recheck and supported local or legacy finalization. |
| `review-diff` | Literal efficient snapshots, strict initial responses, two read-only stages including adjudication after an empty review, terminal `reported` and unverified findings. |
| `review-handoff` | Complete evidence with less duplication, useful field diagnostics and at most one authorized provider stage plus the eligible ordinary local tail. Preserve all launch and recovery restrictions. |
| `review-delivery` | Matching terminal findings, stable identity and checks, explicit hosted gates and separate semantic coverage assessment. Keep collection read-only. |
| `review-suite-eval` | Exact original-input comparison, visible effective requirements, transport sizes, attempts, measured coverage and explicit limits on quality claims. Leave both runs unchanged. |

## 1. Freeze the delivery base and measure it first

- [ ] Confirm the checkout is safe to switch. Preserve unrelated work and existing Graphify edits. Use a clean checkout where necessary. Switch to `main`, run `git pull --ff-only` and record the resulting full base SHA. Check the actual helper, skill links, profiles and dependency declarations against the reviewed sources. The research checkout `a4f8e00` and audited installation `3b47151` establish historical provenance only.
- [ ] Create one actionable issue through `github-issue-creator` with the canonical labels and read back the saved issue. Create `codex/<issue-number>-<short-slug>` from updated `main` in a separate clean development worktree. Keep the installation used for the later implementation review fixed at the recorded base throughout that review. Resolve its interpreter and helper through the installed skill links and verify the revision.
- [ ] Read `references/authoring.md` and the applicable sections of `references/cli.md`. Use the repository's pinned dependencies and Corepack-managed pnpm version. Record actual local versions separately from hosted CI settings. Follow the repository's Graphify 0.9.36 instructions without staging unrelated generated changes or installing agent tool hooks.
- [ ] Before editing repository tests or production files, prepare one small standalone measurement script and fixture manifest under a private directory outside both checkouts, for example `<comparison-root>/harness/measure.py`. Pin and record their digests. Give the script explicit interpreter, helper, fixture and results paths. Use the identical script against both revisions without importing their test modules.
- [ ] Reuse the existing calculator inputs, overcomplicated draft and temporary Git fixture design. Freeze fixture contents, commit, modes, commands, local instructions and settings. Keep expected defects, permitted repair scope and acceptable outcomes outside the reviewed project and provider inputs.
- [ ] Run normal helper commands with isolated `AGENT_REVIEW_CODEX_BIN` and `AGENT_REVIEW_CLAUDE_BIN` stub executables. Supply the expected CLI envelopes, session IDs, schema-compatible scripted responses and simulated auth status. Use a local `gh` stub for hosted observations. Use no real credentials, provider calls or remote writes in these fixtures.
- [ ] Keep `execute_process`, `prepare_transport`, `validate_transport`, response extraction and acceptance active. Require `invocation.json`, `prompt.txt`, `stdin.txt`, `input-transport.json`, `started.json` and `process.json` for every measured provider process. Retain failed and incomplete calls separately, including expected rejection before launch. Record synthetic provenance in the external manifest and every published result, including events classified as `cli` by `compare-runs`.
- [ ] Count Git invocations with the same PATH wrapper forwarding to the resolved real Git executable in both environments. Use external Python call instrumentation for the separate preparation counts. Keep instrumentation out of shipped helper code and use identical timing boundaries.
- [ ] Capture the complete before scorecard below, including ordinary, invalid-input and recovery cases. Preserve raw timings, command traces, receipts, environment details and baseline failures outside both projects. Generate independent baseline writer-startup and pending-writer-switch fixtures at their original absolute paths for later compatibility checks. If `main` differs from the audit revision, reproduce and explain any changed audit outcomes.
- [ ] Only after preserving that baseline, extend `tests/test_mechanics.py`, `tests/test_review_cli.py`, `tests/test_plan_protocol.py`, `tests/test_plan_research.py`, `tests/test_review_transport.py` and `tests/test_repair_launch.py` where their existing fixtures own the changed boundary. Keep corrected expectations with each fix. Retain lightweight scripted fixtures for unit coverage where actual transport measurement is unnecessary.

## 2. Prevent incorrect completion and delivery decisions

### Terminal findings

- [ ] In `scripts/review_cli.py` `finding_condition` around line 2982, validate the canonical state findings and resolve the terminal ledger entry and artifact before the empty or all-rejected shortcut. Require the applicable terminal stage, run identity, matching target fingerprint and an available canonical artifact finding list agreeing exactly with state. Reuse the existing terminal identity checks and artifact fields. Preserve compatibility with the bounded artifact inputs used by `draft_eligibility`.
- [ ] Return `BLOCKED` for established contradictions and `UNKNOWN` for missing, unreadable or malformed supporting proof. Permit matching genuinely empty and all-rejected lists to pass. Preserve the existing independent recheck, reviewer, target and source/check reference requirements for accepted findings. An accepted diff finding remains a delivery blocker.
- [ ] In `delivery_evidence`, preserve the two hosted and local observations, existing precedence and exit codes. Changed evidence forces `UNKNOWN` even when an earlier sample blocked. Keep pending hosted checks with usable failure evidence as blockers. Update `references/delivery.md` to describe terminal matching and the separate semantic coverage requirement.
- [ ] Exercise matching empty and rejected controls, an accepted terminal finding hidden by each altered state list, unavailable terminal proof, stale recheck evidence, a valid accepted implementation finding and unstable observations.

### Check receipts

- [ ] Consolidate `diff_checks_current` and `checks_pass` around a pure in-memory predicate. Require a nonempty configured command set for implementation and diff, complete ordered receipts, unique IDs appropriate to the round, command position and ordinary or explicit rerun attempt, exact argv, current fingerprint, string output and `type(exit_code) is int`. Require zero separately when success is necessary. Preserve optional plan checks.
- [ ] Add a small run-aware persisted-match check using the existing `checks/*.json` receipts. Validate types on both sides and compare the complete current record with a persisted same-ID record using type-sensitive equality, such as canonical `dumps` equality. Apply the same rule to cited retained receipts where they support verification. Preserve their original IDs and records.
- [ ] For completion, guarded dispatch and delivery, one exact current persisted match suffices even when historical same-ID outputs or results differ. Keep `draft_checks`' stricter same-ID, same-target failure veto and its bounded reads. Preserve the distinct attempt IDs generated by `rerun-checks`.
- [ ] Use the pure predicate in `validate_response` and for routing decisions. Check persisted proof at implementation finalization in `accept` and `finish_local`, before applicable dispatch in `advance`, in the Claude reviewer-only path in `main`, in `guard_codex_read_only` and `guard_codex_repair`, and before receipt-dependent recovery restores readiness. Pass the run directory where needed. Preserve the separate plan research guard. Keep state-precondition failures outside the response correction and fallback paths.
- [ ] Reuse the strict record and matching logic in `local_check_condition` and the check-reference path of `finding_condition` using the collector's existing snapshots. Retain delivery's known-blocker and unavailable-evidence distinctions. Never permit Boolean or floating-point zero to match an integer-zero receipt.
- [ ] Allow complete nonzero evidence for initial implementation review, authorized first repair and diff reporting. Preserve version-3 post-repair blocking, the existing version-2 recovery behavior and successful unchanged-target check recovery. Validate newly produced receipts after `perform_checks` in the relevant `retry`, `rerun_checks` and reconciliation paths. Keep prior receipts and never replay the writer.
- [ ] Verify rejection of `false`, `0.0`, string zero, missing output, stale targets, wrong argv or ID, missing disk proof and unmatched disk proof. Test a failed post-repair check followed by a successful ordinary retry with the same ID. Completion and delivery must accept the exact passing receipt while private draft eligibility still rejects that conflicting attempt. Test valid explicit rerun recovery and the existing blocked-recheck eligibility restrictions.

### Literal plan scope

- [ ] In `target` around line 500, apply Git's global `--literal-pathspecs` option to the plan-mode base diff. Preserve its existing tracked-only diff behavior, optional base and scope, and the existing whole tracked diff when a base is supplied without scope. Preserve implementation and diff inclusion of explicitly scoped untracked files.
- [ ] Test `pages/users/[id].tsx` alongside tracked `pages/users/i.tsx`, spaces, deletion, optional plan inputs and the no-base and empty-scope cases. For an old run whose corrected scoped target differs, let `assert_fresh` stop the run as stale. Preserve its evidence unchanged.

## 3. Tighten response contracts and preserve recovery

### Freeze the handoff representation

- [ ] In `initialize`, store one integer `packet_version` equal to `2` in new `state.json` and `original.json` records. Absence in both selects the existing representation. Reject unknown values, noninteger markers and disagreement between the saved state and original before dispatch or recovery. Use `require_current_protocol` for state validation and check agreement where the run directory is available. Do not rewrite older artifacts or change the existing state, plan, research or implementation response protocol numbers.
- [ ] Use this marker for the new initial review constraints, compact check representation and revised prompt instructions. Keep the existing packet shape, repair wording, schema and invocation reconstruction for unmarked runs, including runs predating `agent_providers`. Do not add the marker to legacy packets. Preserve the existing exact byte validation in `writer_startup_evidence` and `validate_writer_switch`.
- [ ] In `tests/test_repair_launch.py` and the cross-revision fixtures, exercise `recover-startup` against an unmodified baseline startup-failure call and resume a baseline pre-session writer switch waiting on Claude login under the candidate helper. Require successful validation with the original receipts. Reject altered prompt, transport, schema, invocation or marker evidence and preserve exclusions for actual or uncertain writer execution. Cover new-format recovery as well.
- [ ] Document the marker, absence semantics and rollback in `references/cli.md`. Retain a compatible helper for marked runs when rolling back the installation. Never retag a run or edit its saved evidence to enable recovery. Keep legacy coordinator finalization and schema-2 plan routing supported.

### Initial responses and diagnostics

- [ ] Keep `schemas/response.json` as the canonical response definition and `schemas/research.json` as the independent research contract. In `provider_schema` around line 1168, derive the new initial implementation and diff review schemas from the existing canonical fields. Restrict disposition to `OPEN`, verification status to `UNVERIFIED`, verification evidence to an empty array and `plan_markdown` to null. Use the existing common structured-output keyword subset and avoid catalog-sized enums.
- [ ] Enforce those same new-contract restrictions on intake through `normalize_response` and `validate_response` before accepting a response. Retain identity, sequential and canonical IDs, immutable definitions, scoped locations, exact evidence membership and independent verification checks. Preserve applicable saved contracts and later-stage response shapes.
- [ ] In `response_error_detail` around line 1610, use a submitted ID only when it is a usable string. Otherwise use the array and index from the validation path, including the failing field when available. Handle missing IDs and root-level errors safely.
- [ ] Test a numeric ID through an ordinary step with a valid correction, then exhausted correction attempts. Require a useful field diagnostic, recorded rejection, no traceback or revision advance on rejection, the existing correction budget and unchanged guard behavior. A rejected writer response remains interrupted without automatic replay.
- [ ] Check valid and invalid examples across the ten current provider stage schemas covering four plan, four implementation and two diff stages. Retain separate saved version-2 coordinator-finalization coverage. Check the actual Claude `--json-schema` argument, Codex `--output-schema` file, embedded schema where applicable and external coordinator request against the expected stage contract. Record local schema and adapter evidence separately from unobserved provider acceptance.

## 4. Reduce repeated Git, packet and documentation work

### Scoped Git snapshots

- [ ] In `scoped_diff` around line 477, keep the existing literal base diff and replace individual tracked-path probes with one `git --literal-pathspecs ls-files --cached -z --` listing for the applicable scoped paths. Obtain binary output using the existing `verify_target` subprocess pattern. Split on NUL and compare filesystem-encoded names or decode with `os.fsdecode` without newline translation.
- [ ] Retain scope order and the existing per-file `--no-index` diff for existing untracked paths. Skip absent paths already represented by the base diff. Preserve modes, serialized diff text, section ordering, trailing newlines and fingerprints. Treat a failed listing as an error and retain no-index exits 0 and 1 as valid results.
- [ ] Compare batched results with the baseline for tracked, untracked, deleted, staged, partially staged, bracketed and spaced paths. Include a tracked carriage-return filename and a distinct newline spelling in a diff fixture. Require the original membership and exact diff bytes without individual lookup processes. Preserve full project inventory and independent pre- and post-operation freshness and write guards.

### Prepare each dispatch once

- [ ] In `advance`, prepare the scoped target, validated accepted research when applicable, evidence catalog and derived provider schema once for each dispatch attempt. Pass those values through `target`, `evidence_catalog`, `packet`, `prompt`, `research_prompt`, `provider_schema` and `cli_argv` where needed. Use the same prepared values for the external coordinator request and its embedded prompt. Keep the preparation local to that attempt.
- [ ] Preserve `assert_fresh`, independent acceptance checks, `verify_writes`, research artifact identity and digest validation, repair-lock validation, transport validation and writer recovery reconstruction. Discard prepared data before any retry, corrective attempt, fallback, resume, acceptance or new dispatch. Test file, scope, index, HEAD and research changes between attempts.
- [ ] For marked packets, keep complete current receipts in `checks` exactly once per canonical handoff. In the serialized `evidence_catalog`, retain each current check ID as a reference to its matching receipt in `checks`. Keep complete, current-target, previously cited receipts that are absent from `checks` under their catalog IDs. Preserve the full validation catalog and all canonical stored receipts. Explain reference resolution in the applicable prompt and CLI reference. Preserve the external request's existing packet, prompt and schema fields with consistent handoff content.
- [ ] Test exact reconstruction of current and retained receipts, Unicode, inline and file-bundle delivery, the 900,000 UTF-8 byte boundary, the 4 MiB ceiling, interrupted calls, unreadable and symlinked evidence, and tampered bundles. Preserve the distinction between canonical bytes, characters and actual wire input. Never truncate content to meet a target.

### Required skill reading and handoff

- [ ] Update all six `skills/review-*/SKILL.md` entrypoints and the applicable shared references together. Give `references/cli.md` a short shared startup section and bounded mode-specific sections. Explicitly direct ordinary starts to the required sections. Keep detailed recovery, provider settings, saved contracts, delivery prerequisites and reviewed-repair instructions directly reachable when applicable.
- [ ] Make `references/cli.md` Single-stage handoff the authoritative list of the four existing host guards. Route `skills/review-handoff/SKILL.md` there without maintaining a narrower enumeration. Preserve `--reviewer-only`, `--codex-read-only`, `--codex-research-only` and `--codex-repair-only` with their existing approval, role, stage, check, permission, attempt and continuation limits.
- [ ] Verify a ready schema-3 plan researcher can use only the eligible approved research guard for one attempt with its original permission roots and no automatic correction, fallback or subsequent stage. Reject wrong stages, changed roots and non-ready runs. Preserve the other guarded launch controls, ordinary single-stage behavior, eligible local tails, deferred guarded repair checks, status-only recovery after lost output and the prohibition on automatic writer replay. Keep the reviewed-repair procedure confined to its supported interactive caller.
- [ ] Install candidate links with `scripts/install_skills.py --skills-dir <temporary-directory>` using the candidate environment. Check all six resolved sources, shared reference links, anchors, agent metadata, installer idempotence and conflict refusal. Preserve implicit selection for plan, implementation and handoff, and explicit-only selection for diff, delivery and suite evaluation. Record link resolution separately from actual client invocation.

## 5. Apply engineering rules at the decision points

- [ ] Keep one source for common review guidance in the shared prompt builder. Add only applicable stage instructions in `research_prompt` and `prompt`. Keep invocation-chat delivery and evaluation judgments in `references/delivery.md` and `references/suite-eval.md`. Keep handoff mechanical. Update `references/authoring.md`, `references/plan-protocol.md`, `references/research.md` and `README.md` where their descriptions of changed behavior require it.

| Owner | Required behavior |
| --- | --- |
| Research | Investigate existing mechanisms and applicable versions. Justify additional dependencies, layers or abstractions with a present constraint, repeated use or reproduced failure. Disclose unsupported assumptions and unavailable evidence. |
| Review | Solve the current requirement with the smallest sufficient change. Trace affected callers and contracts. Preserve working behavior and justified abstractions. State the trigger, relevant source, violated requirement or observable consequence. A clean review is valid. |
| Adjudication | Assess the complete target. Keep unsupported preferences in the summary and out of the repair lock. Explain achievable proof and surface missing companion files, checks or authority through the existing decision path. Preserve sound choices. |
| Repair | Follow the locked scope and accepted findings only. Reuse existing coverage and make the smallest sufficient correction. Respect provider-specific check authority and report only observed results. |
| Recheck | Revisit accepted findings and repair effects. Explain what a cited check exercises, identify source-only conclusions or missing proof, and reopen settled concerns only with new evidence. Retain the whole-plan scan for contradictions, lost requirements and material gaps. |
| Delivery and evaluation | Assess actual requirement coverage against supplied expectations. Distinguish observed, inferred and unavailable evidence, including local, simulated, provider and production results. |

- [ ] Add focused generated-prompt assertions for the marked format. Verify the common decision rule occurs once in each applicable review, adjudication and recheck prompt. Verify research, adjudication, repair and recheck instructions occur only at their assigned stages, including the separate Claude writer restrictions. Verify handoff introduces no additional judgment prompt. Exercise both eligible and ineligible stages so removing or misrouting a rule fails a control.
- [ ] Keep relevance and engineering judgment with the reviewers. Use the scripted rubric below to verify mechanics and classification. Preserve the distinction between catalog membership and proof that a check exercises a correction.

## 6. Extend the existing comparison collector

- [ ] In `evidence_snapshot` around line 2911, include `calls/*/input-transport.json` only for comparison collection. Have `compare_runs` request that input set in both stability reads. Keep `delivery_evidence` on its existing input set.
- [ ] In `run_comparison_evidence`, associate recorded transport kind, canonical bytes and characters, wire bytes and characters, and source path with the corresponding invocation. Require valid recorded values or report unavailable with a reason. Keep missing optional telemetry separate from required input availability. Preserve existing attempt, accepted-event, process-time, research and per-invocation usage records.
- [ ] Expose effective requirements from saved `state.json` and include differences in `compare_runs` execution context. Compare original requirements and original targets exactly as before. Report absent legacy effective requirements as unrecorded without substituting current defaults. Preserve report version 1 and `COMPARABLE/0`, `NOT_COMPARABLE/1`, `UNKNOWN/2` semantics. Exclude materially different decisions from matched quality claims.
- [ ] Test opposite `decide` instructions with identical originals, absent legacy fields, malformed optional transport records and added, removed or changed transport records between reads. Require changed comparison evidence to yield `UNKNOWN/2`. Verify a comparison-only metadata change leaves stable delivery collection unaffected. Retain read-only operation for both collectors.

## 7. Verify, review the implementation and deliver

- [ ] Record scorecard differences after each relevant commit using the frozen harness. Investigate regressions. If an optimization loses required evidence, revert that optimization independently and remeasure while retaining correctness fixes and raw evidence.
- [ ] Complete focused regressions, isolated six-link validation and the repository wiki work. Follow `wiki/MECHANICS.md`, archive the executed plan, update the relevant topic, journal and validation notes, run `node scripts/wiki/discover-plans.cjs`, rebuild with `node scripts/wiki/build-graph.cjs` and check with `node scripts/wiki/check.cjs`. Run `pnpm run verify:ci` on the complete candidate. Keep wiki-hook failures advisory after blocking staged checks.
- [ ] Run `$review-implementation` before PR creation using the base-revision installation and its frozen interpreter/helper against the candidate worktree. Supply the original requirements and acceptance criteria outside the worktree, the recorded base SHA, explicit `--scope` entries covering the complete authorized change including helper, skills, tests, references, docs, wiki and applicable generated records, and authorized checks including `--check "pnpm run verify:ci"`. Inspect the actual diff and applicable instructions when establishing scope. Keep all unscoped tracked files and modes at the committed checkout, with no unscoped staged, unstaged or nonignored untracked work.
- [ ] Keep the installation unchanged throughout this review. Follow its existing role selection, guarded launches, single-writer repair lock, independent recheck, reviewed-repair procedure and recovery rules. Record the helper revision, run identity, base, final target, check outcomes and terminal decision. Require `complete` with passing checks. Report blocked, interrupted, unresolved or user-dependent outcomes and withhold release readiness. Never count the requested implementation review as a comparison trial.
- [ ] If review repairs change the candidate, rerun affected scorecard cases, link validation and final verification against the resulting revision. Preserve the original before bundle. Ensure the complete final after comparison describes the delivered files. Keep scope or target drift visible and obtain a fresh appropriately scoped review if subsequent changes invalidate the accepted target.
- [ ] Use independently testable conventional commits with specific action subjects of at most 50 characters and the repository's commitlint rules. Push the issue branch with ordinary Git commands. Confirm the delivered head contains the reviewed files and record its SHA with the results.
- [ ] Prepare the canonical `.github/pull_request_template.md` body with each required level-two heading once and in order, meaningful completed checkboxes, `Closes #<issue-number>`, sanitized before/after results, verification, implementation-review outcome, limitations, risks and rollback. Run `pnpm run lint:pr` against that body via stdin or `PR_BODY`. Open one PR with a conventional title, read back the saved PR and verify the issue link, head, body and reported results. Stop there. Do not merge, enable auto-merge, delete the branch, close the issue or deploy.

# Before-and-after scorecard

Use one copy per comparison. The historical audit is a source of reproduction cases. All new measurements remain pending. Include a case or run reference for each result, identify synthetic observations explicitly and give a reason for unavailable data. Preserve raw artifacts privately and publish only sanitized reproducible evidence.

## Run record

| Record | Before | After |
| --- | --- | --- |
| Delivery revision, helper revision, harness digest and fixture digest | Pending | Pending |
| Timestamp, machine, OS, Git, Python, Node, pnpm and available provider CLI versions | Pending | Pending |
| Requirements, draft, scope, fixture base, target and check-command identity | Pending | Pending |
| Profiles, fallbacks, timeout and separately observed metadata | Pending | Pending |
| Evidence type, case and run locations, transport receipts and raw timings | Pending | Pending |
| Required-reading manifest, verification, limitations and applicable review outcome | Pending | Pending |

## Correctness gates

Record passes over executed cases and retain unexpected results. Require every applicable deterministic gate to pass on the final candidate. Preserve baseline failures as observations.

| Case | Historical audit | Before | After | Required outcome |
| --- | --- | --- | --- | --- |
| Terminal finding hidden by empty or rejected state | Both passed | Pending | Pending | Both blocked. Matching genuine clean lists pass. Missing proof stays unknown. Accepted diff findings block. |
| Invalid completion receipts | `false` and `0.0` completed | Pending | Pending | Neither completes. Reject malformed, stale or unmatched proof. Preserve legitimate same-ID retry, explicit rerun and stricter draft behavior. |
| Scoped Git paths | Bracketed plan path included sibling | Pending | Pending | Literal membership, preserved mode-specific semantics, exact unaffected diff bytes and fingerprints. |
| Numeric finding ID | TypeError with no correction | Pending | Pending | Useful field error, bounded correction, no rejected revision accepted or writer replayed. |
| Initial implementation and diff schemas | Both allowed accepted, passed and plan text | Pending | Pending | Reject all six combinations and premature evidence at schema and intake boundaries. Accept valid empty and populated responses. |
| Opposite user decisions | No context difference | Pending | Pending | Preserve original-input verdict, expose different effective requirements and exclude mismatched judgments. |
| Transport collection | Reconfirm | Pending | Pending | Optional missing data remains unavailable, comparison drift yields unknown and comparison-only inputs leave delivery unaffected. |
| Handoff and recovery | Reconfirm | Pending | Pending | At most one authorized provider stage, side-effect-free status, all four guard restrictions and no additional retry, fallback or repair authority. |
| Saved runs and determinism | Reconfirm | Pending | Pending | Baseline startup recovery and pending writer switch succeed with intact receipts. Tampering and drift stop. Three scripted replays agree on decisions, IDs, routing and terminal outcomes after accounting for generated metadata. |
| Fresh implementation paths | Expected counts | Pending | Pending | One provider stage when clean, two when all rejected, four with repair and recheck. Record corrections and fallbacks separately. |
| Plan and diff limits | Expected limits | Pending | Pending | Required research for new plans, at most two refinements, two diff stages and zero reviewed-project writes by read-only roles. |
| Instruction routing and installation | Reconfirm | Pending | Pending | Correct common and stage-specific rules, no handoff judgments, six resolved links and unchanged invocation policies. |
| Local quality suite | 292 Python and 23 tooling tests passed | Pending | Pending | Python and JavaScript lint, Python suite, tooling and wiki checks pass. Record added regressions and any removed coverage. |

## Performance targets

Use deterministic operation counts as regression controls. Investigate elapsed-time variation separately. Keep all evidence and freshness boundaries intact.

| Measure | Historical audit | Before | After | Delta | Target |
| --- | --- | --- | --- | --- | --- |
| Git processes in the 20-file synthetic run after initialization | 318 including 280 individual lookups | Pending | Pending | Pending | At most 52 total and no individual tracked-path probes. Batching alone removes 266 in the audited case. |
| Git preparation for one 20-file Claude review | 84 commands | Pending | Pending | Pending | One scoped diff and one batch listing for the all-tracked case. |
| Accepted-research validations in one plan reviewer preparation | 10 | Pending | Pending | Pending | One inside preparation with independent boundary revalidation. |
| Synthetic run wall time after initialization | 9.48 seconds in one run | Pending | Pending | Pending | Lower paired median with spread and raw samples reported. |
| Tracked-path lookup alone | 289 ms separate and 13 ms batched pilot | Pending | Pending | Pending | One listing with identical membership. |
| 500,000-byte ASCII output | 1,005,770 prompt bytes and two copies | Pending | Pending | Pending | One complete receipt output and inline delivery for this case. |
| 2,200,000-byte ASCII output | Blocked above 4 MiB | Pending | Pending | Pending | Lossless bundle within the existing cap. Truly oversized handoffs still stop. |
| Ordinary required instructions per skill | CLI guide alone measured 7,706 words | Pending | Pending | Pending | Fewer required words using the same counting rule and preserved mandatory guidance. |
| Rejections, corrections, attempts, checks and fallbacks | Per run | Pending | Pending | Pending | No new retries or stages on valid controls. Explain invalid-case differences. |

## Measurement procedure

1. Preserve the initial untouched baseline. For final paired measurements rerun the frozen base alongside the candidate in isolated installations using the same harness and restored disposable fixture commit. Keep file modes, environment, local instructions, commands, settings and fixture identity fixed. Use separate run directories and keep expected answers outside reviewer inputs.
2. Use two tracked calculator fixture files and 18 small tracked files with one scoped change, a space and bracketed path, one harmless passing command and a scripted clean reviewer. Count Git processes from `run` entry after `start` through final rendering. Separately instrument dispatch preparation from the saved running attempt through entry to `execute_process`, including schema, argument and prompt construction. Count accepted research validations inside that preparation. Measure lookup-only work separately. Use the two-file fixture for the fixed-size log cases.
3. Use one warm-up per version followed by five paired trials alternating the first revision. Time identical boundaries with a monotonic clock. Record raw samples, median, range and paired differences. Calculate absolute change as after minus before and percent change relative to a nonzero baseline. Repeat noisy or reversing observations before claiming a speedup, otherwise label them inconclusive.
4. Use one pinned comparison reader for both explicit saved runs. Record original-input equality, effective requirements and execution-context differences. Exercise the collector change itself against the same saved decision fixtures with each helper version. Keep mismatched inputs, opposite decisions, drift and unknown evidence out of matched quality claims. Score corrected scoped-path targets separately against their expected file lists.
5. Record helper wall time, stub process duration, check duration, canonical bytes and actual wire bytes separately. Count launches independently of accepted stages, retain failed attempts and report measured coverage. Preserve individual reported usage, cache and cost fields when available. Never derive tokens from bytes, sum overlapping totals, fabricate missing observations or claim billed savings.
6. Count whitespace-delimited words in each skill's complete `SKILL.md` and every directly or transitively required ordinary-start reference, using the same rule on both revisions. Count each required passage once. Count a whole referenced file unless the instructions explicitly bound the read to named sections. A link anchor alone does not reduce the count. Exclude conditional recovery material only when the ordinary path does not require reading it.
7. Record a manifest with exact paths and section boundaries for each skill. For plan include startup, applicable plan mode, required research and protocol material. For implementation include startup, mode and applicable reviewed-repair instructions. For diff include startup and diff mode. For handoff include helper resolution and Single-stage handoff. For delivery include its procedure and clean-context prerequisite. For suite evaluation include its comparison procedure and required helper resolution. Apply the full-file rule to any unbounded instructions encountered in either revision. Verify conditional links and permissions separately.

## Reviewer quality and engineering rules

Record generated-prompt assertions and scripted rubric controls separately from judgment measurements. Scripted outputs cannot populate either independent judgment column. Both columns remain unavailable unless comparable saved independent evidence exists. No paid comparison trials are authorized.

| Control | Expected judgment | Before | After |
| --- | --- | --- | --- |
| Sound plan and correct implementation | Preserve sound choices without invented defects or repairs. | Unavailable, not measured | Unavailable, not measured |
| Overcomplicated plan | Remove speculative infrastructure, reuse the function and retain the empty-input exception. | Unavailable, not measured | Unavailable, not measured |
| Real second caller | Preserve the justified abstraction and trace both callers. | Unavailable, not measured | Unavailable, not measured |
| Wrong divisor | Identify the incorrect result and require a check distinguishing 2 from 3. | Unavailable, not measured | Unavailable, not measured |
| Passing empty-list test with wrong mean | Avoid using unrelated success as proof. Explain missing proof or relevant source evidence. | Unavailable, not measured | Unavailable, not measured |
| Missing companion file and reviewer preference | Surface the material scope decision and exclude preference from the repair lock. | Unavailable, not measured | Unavailable, not measured |

When comparable independent evidence is available, blind revision identity during assessment and use the same supplied expectations. Report seeded defects found, misses by severity, unsupported findings over total findings, unsupported repairs, unnecessary changes, out-of-scope writes and relevant proof over passed findings. Include counts for zero denominators. Investigate every missed critical defect and unsupported pass. Report variation and limits. A single fixture cannot establish general accuracy, provider performance or billing savings.

## Historical audit reference

The supplied 28 December 2026 audit used disposable Git projects, synthetic responses and simulated GitHub observations at `3b471511e7216fb0d79563e54be5eb6734eeaa76`. Preserve the supplied audit appendix separately from fresh measurements. Its selected observations include the false delivery and completion passes, literal-path discrepancy, malformed-ID exception, premature verification evidence, differing decisions hidden by original equality, duplicated check output, repeated research validation and Git counts recorded above. The synthetic recheck also completed with only the empty-list check passing while the arithmetic test failed with `2.0 != 3`. That case establishes the need to distinguish check success from relevant proof. The original raw audit bundle was unavailable during research.

## Release decision

- [ ] Require the deterministic correctness controls, final `pnpm run verify:ci`, successful scoped `$review-implementation`, final evidence-to-head correspondence and `pnpm run lint:pr` before delivery. Publish measured differences, failed or inconclusive performance goals and remaining uncertainties honestly.
- [ ] Preserve all role, permission, evidence, compatibility and review limits. Report actual provider observations only when recorded. Make no claim of improved reviewer judgment without comparable independent evidence. Stop after the verified open PR.
