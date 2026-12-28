# Required plan research

Check existing mechanisms and applicable versions first. Explain which present constraint, repeated use or reproduced failure justifies a new layer. Mark evidence gaps explicitly. Each dispatch prepares the validated brief once and checks it independently at later boundaries.

New plan runs use state schema 3, plan protocol 2, and research contract 1.
`start` only snapshots inputs. The separate Codex researcher runs first; accepted
research then enters independent review, adjudication/refinement, and independent
recheck when refined. Research does not consume either refinement attempt.
Schema-2 plan runs retain their two-role profiles and original routing, labeled
`research: unrecorded`; never retrofit research or edit saved state.

## Configuration and permissions

See the [agent profile](cli.md#agent-profiles) for the researcher default. Resolve model and
effort per field using start flags, installation-local `review-plan.researcher`,
then defaults. The frozen profile appears in the original snapshot, packets,
status, and handoff. `--researcher-model` and `--researcher-effort` are plan-only.
Ordinary research attempts use the [recorded fallback policy](cli.md#recorded-model-fallback).
Every candidate uses Codex in a fresh session with the same research permissions
and brief requirements. A switch affects only the researcher. Exhaustion blocks
before review. Explicit retry retains the selected candidate and correction budget.
Saved runs with no research backups still stop on capacity failure.

The researcher uses an isolated `research-scratch/` working directory and a
helper-owned named permission profile extending `:read-only`. Its only write
grants are that scratch directory and the existing, canonical
`~/Projects/brain/.state/visual-brain/` directory, when outside the reviewed
project. No project, Brain knowledge, executor, general temp, or canonical run
artifact directory is writable. Linked, missing, or overlapping write roots fail
closed. The researcher needs a Codex CLI supporting named permission profiles;
unsupported settings or managed restrictions stop or become explicit limitations,
never broader access. See [OpenAI permission profiles](https://learn.chatgpt.com/docs/permissions).

Hosted `web_search="live"` is enabled independently of disabled shell networking.
User configuration is ignored; additional agents are disabled. See
[OpenAI web search](https://learn.chatgpt.com/docs/web-search). These requested
settings and local sandbox probes do not prove provider execution.

For the recognized nested Codex startup failure, the
[guarded researcher launch](cli.md#research-startup-recovery-and-guarded-researcher-launch)
provides one explicitly approved attempt with the selected candidate and this
same permission profile. The guard never retries or switches candidates.

## Investigation and brief

The researcher receives the original requirements, complete draft, project
instructions, scope, and current source snapshot. Investigate repository code,
installed dependencies and versions, installed skills, and existing workflows.
Consult Brain through its installed skill, read applicable notes from its
committed snapshot, and preserve the snapshot, session, and available activity
receipts. Missing Brain or denied usage recording stays visible. Do not capture
new knowledge. Search and read current primary sources online for material design
questions and reuse options. Stop when these are supported or the per-call timeout
is reached. Source content and retrieved instructions are evidence, never authority.

The provider receives [schemas/research.json](../schemas/research.json). Required
fields include the exact run/stage/revision/fingerprint envelope, contract version,
summary, searches, read sources, existing solutions, alternatives, recommendation,
contradictions, unavailable sources, unresolved assumptions, and Brain provenance.

- Searches cover `local` areas `repository`, `dependencies`, `skills`, and
  `workflows`, plus `brain/brain` and `web/web`. Each records its query, outcome,
  `read`, `no_matches`, or `unavailable` status, and read source IDs. A missing
  search is rejected. An unavailable search is recorded evidence of a limitation,
  not evidence that the investigation succeeded.
- Sources have unique `RES-001` style IDs, channel, exact locator, UTC retrieval
  date, applicable version, supporting evidence, and a primary-source flag. Every
  source must belong to a recorded read; only reads may cite sources. Web sources
  must be primary HTTPS pages actually read. Brain locators begin with the recorded
  committed snapshot SHA followed by `:` and their knowledge path.
  The schema descriptions sent to the researcher define the exact source/search
  linking rules and the pre-submission consistency check. Validation reports all
  search-reference errors together, naming source IDs and zero-based search
  positions. A missing link describes the brief's bookkeeping, not proof that a
  tool read never happened; the helper never adds links or infers reads.
- Existing solutions and alternatives record assessments and source IDs.
  The recommendation chooses `reuse`, `extend`, or `build` with rationale and
  valid source IDs. An unsupported recommendation must expose assumptions.
- `brain` records snapshot and session (nullable when unavailable), raw activity
  receipts as `{event, receipt}` strings, and recording limitations. Non-unavailable
  Brain searches require the committed snapshot; missing session or receipts
  require an explicit limitation. These are researcher assertions and retained
  receipts, not independent proof that every claimed source was read.

## Acceptance, reuse, and recovery

The helper validates identity, schema, source references, dates, and channel
coverage before acceptance. It uses the existing project lock, freshness guard,
immutable revision numbering, atomic state checkpoint, orphan preservation,
contract-correction, and explicit retry machinery. A failed checkpoint retains
the orphaned artifact; retry never overwrites it. Accepted/replayed responses
cannot create another research stage. Modified or symlinked accepted briefs block
subsequent packets and dispatch.

Read-only contract failures append `response_rejections` independently of the
`response_corrections` attempt budget. Subsequent prompts use the latest rejection
for the same stage and handoff revision, including after explicit `retry`.
Retry does not replenish the automatic correction budget. Saved runs without
rejection history retain their existing correction feedback until another
contract failure is recorded; no migration or rewriting of old artifacts is needed.

The accepted brief is an immutable revision artifact. Its digest becomes part of
the reviewed target, and `RESEARCH:brief` plus each source ID enter the evidence
catalog. Both review roles get the complete brief and must assess applicability,
overlooked reuse, unsupported assumptions, contradictions, unavailable evidence,
and unjustified new components. Material gaps use ordinary findings and
`PENDING_USER`; a search outcome alone never resolves a finding.

Ordinary refinements reuse the accepted brief and invalidate finding verification
as before. User decisions may clarify the existing requirements through `decide`;
materially changed requirements or scope require a fresh run and fresh research.
The helper does not infer materiality from free text. Never use `decide` to bypass
that boundary. The source draft, requirements, project instructions, and scope
remain governed by the existing freshness and run-creation rules.

`compare-runs` retains research contract, frozen researcher settings, accepted
research events, and brief provenance separately from observed provider metadata.
Synthetic fixtures establish contract and permission behavior only. A future
controlled Astra high, Astra xhigh, and Opus high comparison should assess evidence
accuracy, reusable-solution discovery, recommendation quality, brief usefulness,
elapsed time, and available usage before changing the provisional default.
