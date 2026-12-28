# Review-suite comparison

Require explicit baseline and candidate run directories. Resolve the installed helper/interpreter using [Resolve the helper](cli.md#resolve-the-helper), then collect recorded evidence:

```sh
PYTHON HELPER compare-runs BASELINE_RUN CANDIDATE_RUN
```

Report version 1 compares original requirements as exact strings and targets as JSON values, preserving plan, source and diff text. COMPARABLE/0 means equal inputs. NOT_COMPARABLE/1 means different inputs. UNKNOWN/2 means missing or malformed required originals/state or changing evidence. Inspect historical contracts without migration or substituting defaults.

Check `effective_requirements` (null when unrecorded), profile, instructions, checks, protocols and recovery history. Compare frozen fallbacks, selections, switches, corrections, rejections and timeouts. Equal inputs can yield opposite decisions. Exclude those runs from matched quality claims.

For each run inspect the following evidence.

- Count every recorded `calls/*/invocation.json`, including failures and rejections. A directory without an invocation is incomplete. Missing process receipts leave outcome and duration unavailable. Transport reports its source, kind, canonical and wire bytes and characters, or an unavailable reason. Transport drift forces UNKNOWN.
- Count accepted CLI, external, deterministic, operator, synthetic and unclassified events independently. Never pair by position or stage name. External attestation supplies no CLI measurement. Stubs can produce CLI records. Label simulated, live provider and production evidence separately.
- Separate requested settings, accepted settings and observed metadata. Unknown effort stays unknown. Differences alone do not establish fallback. Compare provider CLI and check process times separately with measured coverage. CLI time includes tool work. Count state receipt copies only once.
- Inspect research contract, profile, accepted events, brief provenance, findings, current and historical receipts and evidence paths. Label missing research unrecorded.

Individual telemetry retains source paths and original field names. Claude JSON exposes `usage.input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`, `total_cost_usd`, and each `modelUsage` model's `inputTokens`, `outputTokens`, `cacheReadInputTokens`, `cacheCreationInputTokens`, `costUSD`. Fresh usage is labeled a reported main-loop result and cost/model totals as reported invocation totals. Resumed incremental accounting stays unknown; recorded cumulative totals are visible without inferred deltas. See [Claude cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking).

Codex JSONL `turn.completed` usage preserves `input_tokens`, `cached_input_tokens`, `output_tokens`, optional `reasoning_output_tokens`, event position, and recorded thread/session identity. These are reported turn-completion measurements; resumed additivity is not inferred. USD cost is unavailable when absent. See [Codex non-interactive output](https://learn.chatgpt.com/docs/non-interactive-mode).

This report version emits no cross-call token/cost totals or cumulative deltas. Do not add model breakdowns to their enclosing totals or describe estimates as billed savings. Missing optional telemetry does not invalidate input comparability. Relevant file sets/bytes are reread before returning; added, removed, or changed originals/state/call/check/output records force UNKNOWN, without locks or caches.

Use the packet to assess coverage, unsupported findings, scope, plan simplicity, and verification only against explicitly supplied maintainer expectations. Cite expectations and run evidence. Without expectations, semantic quality is unavailable. Finding counts and typed output do not prove quality; do not attribute every difference to the skill. Return a concise side-by-side comparison and limitations. Save any report outside both reviewed projects. Leave runs/projects unchanged and invoke no providers, GitHub, or project commands.
