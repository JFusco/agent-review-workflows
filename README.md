# Agent Review Workflows

Agent Review Workflows provides six installable agent skills for evidence-backed review and evaluation:

- `review-plan`: a Codex researcher investigates reuse and current evidence; a configured reviewer critiques and rechecks; a Codex coordinator adjudicates and refines; the helper completes the plan review.
- `review-implementation`: a configured reviewer finds and rechecks defects; a Codex coordinator locks accepted repairs; the helper finalizes new successful runs locally; a separate Codex implementer makes the scoped repair by default.
- `review-handoff`: dispatches one authorized stage of an existing review run through the helper, then reports its status.
- `review-diff`: a configured reviewer and Codex coordinator report findings for a scoped local Git change without repair.
- `review-delivery`: assesses an explicit GitHub PR against a terminal review run, its issue, and required checks without changing them.
- `review-suite-eval`: compares the evidence and observable cost of two existing review runs without changing them.

Start with [the shared startup instructions](references/cli.md#ordinary-startup) and the section for your mode. New packets reference each current check once. Python `jsonschema` validates response structure alongside explicit identity, freshness and permission checks. [Delivery](references/delivery.md) verifies terminal findings even for empty lists. [Comparison](references/suite-eval.md) separates original inputs, later decisions and observed transport sizes.

New runs use these defaults unless an installation profile or a start flag overrides them. The helper records each [fallback](references/cli.md#recorded-model-fallback) and preserves the role's authorized scope.

| Role | Primary | Fallback |
| --- | --- | --- |
| Plan research | Astra 6.3 High | Sol 6.2 XHigh |
| Independent review and recheck | Opus 5.6 High | Astra 6.3 High |
| Coordination | Astra 6.3 XHigh | Sol 6.2 XHigh |
| Implementation repair | Sol 6.2 XHigh | Opus 5.6 High, before work starts only |

A [repair fallback](references/cli.md#repair-fallback) requires proof that Codex rejected the request for capacity before a session started. Opus gets the same approved files and findings in a fresh writer session. An interrupted or uncertain repair still requires reconciliation.

Invoke a skill in Codex by name. Finishing ordinary work does not launch a cycle. Plan review always stops before application implementation.

Review runs keep a revision-bound decision ledger and separate review from repair. Revised plans and repaired implementations require independent rechecks before completion. Diff reviews report accepted findings as unverified. Only the implementation writer may change a reviewed project. Plan research permits isolated scratch and Brain usage-metadata writes. Evaluation reads existing artifacts only.

## How it works

New plan reviews use `research → review → adjudicate → recheck` when refinement is needed. The coordinator always checks completeness, even after a clean review. Without retries or fallbacks, unchanged sound plans finish in three calls and first-pass corrected plans finish in four. A run allows at most two refinements. Stage-specific JSON responses carry only new findings, owned assessments, and any complete refinement. The helper assigns finding IDs, preserves canonical definitions, validates current evidence, and routes completion. Research is validated and cited before review and reused through refinements. See [required research](references/research.md) and the [plan protocol](references/plan-protocol.md) for the contracts. Schema-2 saved plan runs retain their original two-role routing with research labeled unrecorded.

Implementation reviews follow this sequence:

1. The helper snapshots an explicitly scoped target and records its fingerprint.
2. For implementations, it runs the configured checks and gives the reviewer the frozen-base diff, scoped sources, verbatim requirements, and exact check receipts.
3. The configured reviewer independently reports located, severity-ranked findings. The coordinator decides them, may add an evidenced in-scope gap, and locks the accepted repairs, authorized files, checks, fingerprint, and revision in its adjudication entry.
4. The implementer alone makes one scoped repair. The reviewer rechecks it once; an incomplete recheck ends unresolved, while a passing recheck proceeds to deterministic local finalization.
5. The workflow writes a readable handoff with the decisions, repair lock, and scoped Git diff, plus immutable revision artifacts outside the reviewed project.

New implementation runs need one provider stage with no findings, two when all findings are rejected, and four when repaired findings pass independent recheck, excluding retries. Their finalize ledger entry is local; supported version-2 runs retain coordinator finalization. These are deterministic routing counts, not measured latency or billing savings.

Transient configured-check failures on an unchanged implementation target can be recovered with `rerun-checks`. The command retains old receipts, creates revision-bound current receipts, and never replays model or repair work.

A blocked plan researcher can use an explicitly approved
`step --codex-research-only` after sandboxed freshness recovery. It runs one
attempt with the existing restricted research profile and stops before review.
See [researcher launch recovery](references/cli.md#research-startup-recovery-and-guarded-researcher-launch).

Recognized Codex repair startup failures with unchanged files and complete original
receipts can use `recover-startup`. An explicitly approved `step --codex-repair-only`
launches one locked writer while retaining its command sandbox, then leaves fresh
checks and independent recheck for sandbox continuation. Unknown or partial writes
still require reconciliation. See [writer launch recovery](references/cli.md#repair-startup-recovery-and-guarded-writer-launch).

Diff reviews require a frozen Git base, scoped files, and a local check. They run `review → adjudicate` and end at `reported`, including when findings remain accepted or checks fail. The final report and handoff retain the decisions and check evidence; diff mode never repairs or independently verifies findings. See the [CLI procedure](references/cli.md) for the exact contract.

PR delivery assessment compares an explicit PR with one terminal run. The read-only `delivery-evidence` command collects local identity, receipts, linked issue content, and hosted gates; the invoking conversation assesses semantic coverage before declaring readiness. See the [delivery procedure](references/delivery.md).

No model is silently substituted, and publication, deployment, or merge actions are outside the workflow.

## Use

From any project in Codex CLI, invoke `$review-plan` with a draft, `$review-implementation` for review and scoped repair, or `$review-diff` for a read-only change report. `review-diff` is explicitly invoked; it is installed with the other skills but is not selected implicitly. A plain skill cannot change the invoking conversation's model; current-chat coordinator stages are allowed only when that conversation exactly matches the run's frozen coordinator profile.

For one stage of an existing run, invoke `$review-handoff` with its run directory. It uses the existing `step` command and the run's frozen CLI model settings, with no dedicated handoff model or additional stage. See [Single-stage handoff](references/cli.md#single-stage-handoff).

Invoke `$review-suite-eval` with explicit baseline and candidate run directories to compare recorded outcomes. It runs in the invoking conversation, has no helper profile, and is not selected implicitly. See the [comparison procedure](references/suite-eval.md).

Invoke `$review-delivery` with an explicit GitHub PR URL and completed implementation or reported diff run directory. It runs in the invoking conversation, has no helper profile, and is not selected implicitly. A matching local target alone does not establish PR readiness.

New implementation and diff runs require Git, an explicit local `--base`, one or more `--scope` files, and at least one `--check`. They fail before creating artifacts if the base is invalid or the initial scoped diff is empty. Plan runs keep base and checks optional. Previously created runs retain their recorded contracts.

## Configure models and effort

Add any desired partial overrides to the ignored `runtime.local.json` beside this README. Missing fields retain the built-in profile:

```json
{
  "skills": {
    "review-plan": {
      "researcher": { "model": "gpt-6.3-astra", "effort": "high" },
      "reviewer": { "model": "claude-opus-5-6", "effort": "high" },
      "coordinator": { "model": "gpt-6.3-astra", "effort": "xhigh" }
    },
    "review-diff": {
      "reviewer": { "model": "claude-opus-5-6", "effort": "high" },
      "coordinator": { "model": "gpt-6.3-astra", "effort": "xhigh" }
    },
    "review-implementation": {
      "reviewer": { "model": "claude-opus-5-6", "effort": "high" },
      "coordinator": { "model": "gpt-6.3-astra", "effort": "xhigh" },
      "implementer": { "model": "gpt-6.2-sol", "effort": "xhigh" }
    }
  }
}
```

Select a Codex primary reviewer with `--reviewer-provider codex --reviewer-model gpt-6.3-astra`. A provider-only selection defaults to Astra 6.3 High when the profile omits model and effort. The default reviewer is Claude Opus 5.6 High.

`start` also accepts `--reviewer-model`, `--reviewer-effort`, `--coordinator-model`, `--coordinator-effort`, plan-only `--researcher-model` / `--researcher-effort`, and implementation-only `--implementer-model` / `--implementer-effort`. Explicit flags override the installation profile, which overrides built-in defaults. The complete result is recorded in the run and used unchanged on resume. Configuration errors fail before run artifacts are created; new runs use a 30-minute per-call timeout, one recorded corrective re-prompt for read-only contract rejections, and bounded, recorded read-only model fallbacks for explicit capacity failures. See [fallback configuration and recovery](references/cli.md#recorded-model-fallback). Existing runs retain their saved candidates and gain contract correction; `retry --timeout` changes a blocked run's per-call timeout.

New plan runs use state schema 3, plan protocol 2, and research contract 1. All research attempts require a Codex CLI with named permission profiles. Existing current-protocol runs retain their frozen profiles, including Sol 6. New implementation runs use state version 3 with local finalization; supported version-2 implementation runs keep coordinator finalization. Obsolete runs without current protocol markers stop before dispatch; preserve their artifacts and start a new run. Updating the helper does not migrate run artifacts. Future read-only CLI attempts start fresh from the complete current packet; historical and in-flight calls remain unchanged. For an explicit Fable 5.2 review, see the [per-run reviewer override](references/cli.md#agent-profiles).

Large CLI packets use validated, readable evidence bundles above 900,000 UTF-8
bytes; smaller packets remain inline. The canonical 4 MiB ceiling and all review
pass limits remain in force. Fresh read-only attempts avoid accumulated session
history, but an individual scope can still exceed model context. See
[packet delivery and sessions](references/cli.md#packet-delivery-and-sessions).

## Install

Requires macOS or Linux, Python 3.11+, Git for implementation and diff reviews, authenticated CLIs for the frozen primary and fallback providers, and access to the configured models. From this directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.lock
corepack enable
corepack install
pnpm install --frozen-lockfile
.venv/bin/python scripts/install_skills.py
```

The installer adds links under `~/.agents/skills` and refuses to replace unrelated existing files. `--skills-dir` overrides that location. The source tree can live anywhere; links should be reinstalled after moving it. No global provider, model, permission, or project settings are changed.

`review-suite-eval` uses `compare-runs` on saved artifacts, separates attempts from accepted stages, and preserves individual telemetry without inferred token/cost totals. It does not invoke a provider.

`review-delivery` reads the saved run and GitHub PR evidence without invoking a provider or changing either.

If the Codex executable on PATH cannot access a selected model, install with `--codex-bin /path/to/compatible/codex`. This updates only `codex_binary` in ignored `runtime.local.json` and preserves saved skill profiles. `AGENT_REVIEW_CODEX_BIN` and `AGENT_REVIEW_CLAUDE_BIN` override local executable selection; otherwise the helper uses PATH. Runs capture the selected executable. Missing or unsupported models stop the cycle without substitution.

[CLI use and recovery](references/cli.md) describes profile validation, explicit scope, artifact storage, current-chat coordinator integration, and continuation after interruption. [Authoring](references/authoring.md) records best-practice sources and evaluation principles.

## Validate

```sh
pnpm run verify:ci
.venv/bin/python scripts/create_trial.py
```

The complete quality gate runs Python and JavaScript lint, the workflow unit
suite, temporary-repository hook and commit-policy tests, and context-wiki
integrity. Husky applies staged checks before commits, Commitlint enforces scoped
conventional messages, and the pre-push hook runs the same full gate. GitHub runs
the quality gate and validates both pull-request titles and introduced commits.
No `ai-commit` or `ai-pr` tool is installed or used.

The trial creator makes separate disposable Git projects and prints their run directories. It does not call models. Running `review_cli.py run RUN` invokes paid/subscription provider sessions according to your existing CLI authentication. Keep trial runs separate from production projects. See [VALIDATION.md](VALIDATION.md) for executed results and limits.

`calls/` captures prompts, CLI output, and observable execution metadata; `artifacts/` preserves revision lineage; `handoff.md` is the readable decision ledger; `final.md` contains a completed plan/implementation view or a terminal diff report. These are sensitive local project artifacts, not files to publish automatically.

## Optional companions

[Codex Security](https://openai.com/business/solutions/cybersecurity/) can scan code changes, OpenAI's [security-threat-model](https://github.com/openai/skills/blob/main/skills/.curated/security-threat-model/SKILL.md) can analyze repository threats, and [gh-fix-ci](https://github.com/openai/skills/blob/main/skills/.curated/gh-fix-ci/SKILL.md) can help diagnose GitHub Actions failures when separately authorized. These tools are not installed by this repository, invoked automatically, or imported into its canonical review ledger.

## Project layout

- `skills/` contains the installable skill instructions and agent metadata.
- `references/suite-eval.md` contains the maintainer comparison procedure.
- `references/delivery.md` contains the PR assessment procedure.
- `scripts/review_cli.py` implements the review protocol and recovery commands.
- `scripts/install_skills.py` installs safe, idempotent skill links.
- `schemas/response.json` defines the structured handoff contract.
- `references/` documents CLI operation, recovery, and authoring principles.
- `tests/` covers protocol, scope, recovery, and model-setting invariants.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for environment setup, test commands, and change boundaries.

## Maintainer code map

Graphify 0.9.36 maps maintained scripts. The Markdown-only context wiki records
decisions and history. The [Graphify skill](.agents/skills/graphify/SKILL.md)
covers map queries and local previews.

GitHub [refreshes the shared map](.github/workflows/graphify-refresh.yml) after
mapped changes reach `main`. A routine pull needs no local rebuild or map commit.
Follow the [safe sync procedure](.agents/skills/graphify/references/sync.md)
to protect local edits before pulling and verify the map afterward. Restoring
an old backup over the new map can bring back obsolete changes.

For a new clone, install Graphify 0.9.36, run `pnpm install --frozen-lockfile`,
then run `graphify hook install` and `graphify hook status`. These native Git
hooks can update local files after commits and checkouts. Keep caches, machine
paths and query memory local. Do not install agent tool hooks.
