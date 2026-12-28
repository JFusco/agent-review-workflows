# PR delivery assessment

Require an explicit GitHub PR URL and terminal implementation or diff run directory. Resolve `PYTHON` and `HELPER` using [Resolve the helper](cli.md#resolve-the-helper). This assessment runs in the invoking conversation and adds no review stage or canonical ledger entry.

```sh
PYTHON HELPER delivery-evidence RUN --pr PR_URL
```

The command returns one JSON object with `report_version: 1`, UTC `observed_at`, run/PR identities, raw `evidence`, per-gate `conditions`, aggregate `status`, and `limitations`. Sources include saved requirements, scope, findings, immutable artifacts, current/historical check receipts, PR and every explicitly linked issue's title/body/state, check URLs, and command exit results. Unavailable evidence has an explanation. Semantic coverage is `not_assessed`.

Collection uses the exact PR fields `url,title,body,state,isDraft,headRefOid,baseRefOid,updatedAt,closingIssuesReferences,mergeable,reviewDecision`, issue fields `url,title,body,state`, and required checks `name,state,bucket,link`, through `gh pr view`, `gh issue view`, and `gh pr checks --required`. It reads multiple/cross-repository linked issues by explicit URL, invokes [verify-target](cli.md#verify-a-terminal-target-for-delivery) directly with observed commits, then rereads the same issue/check evidence and ends with a second PR read. Each command uses a 30-second timeout; there is no polling or credential acquisition. Local input bytes and path sets are rechecked. Collection order alone does not indicate a change.

| Condition | PASS | BLOCKED | UNKNOWN |
| --- | --- | --- | --- |
| identity | Nested verify-target passes every condition | Known nested mismatch/ineligible run | Missing commit identity or nested unavailable evidence |
| local_checks | Nonempty configured set, complete current receipts with an exact on-disk match for each, integer zero exits | Nonzero, stale, or available on-disk receipts with no exact current match | Missing/incomplete/unreadable receipts |
| finding_verification | Canonical findings match the terminal artifact, including empty or rejected lists. Accepted findings also require PASSED independent recheck and current references | Wrong run, stage, target, findings or stale verification | Missing or malformed proof |
| pr_state | OPEN, explicitly non-draft, matching PR identity | Draft/CLOSED/MERGED or different valid identity | Missing/unsupported state or identity |
| mergeable | MERGEABLE | CONFLICTING | UNKNOWN/empty/missing/unsupported |
| review_decision | APPROVED | REVIEW_REQUIRED/CHANGES_REQUESTED | Empty/missing/unsupported; no inference that reviews are unnecessary |
| required_checks | Nonempty explicit successful states and pass buckets, successful collection | Fail/cancel/pending, including usable nonzero output | Empty/no-required/skipped/neutral/malformed/contradictory success or unexplained nonzero all-pass output |
| linked_issues | Nonempty explicit linked URLs and complete requested fields | Issue state alone never blocks | Missing/ambiguous/inaccessible content |
| stable_observation | Required hosted/local samples and nested checkout observation unchanged | None | Changed evidence, detected HEAD/status drift, or unavailable required reread |

Retained same-ID local receipts from earlier executions may differ without invalidating an exact current match. Both hosted check observations use the same validity rules; unexplained nonzero all-pass output makes the required reread unavailable.

For stable samples BLOCKED/1 takes precedence over UNKNOWN/2 and PASS/0. Usable hosted failures and pending rows block even on nonzero exits, including pending exit 8. Stable checkout HEAD mismatch blocks. Any hosted or local drift, including nested checkout drift, forces UNKNOWN/2 even after a blocker. Keep both observations and the nested report. See GitHub CLI fields for [PRs](https://cli.github.com/manual/gh_pr_view), [issues](https://cli.github.com/manual/gh_issue_view) and [checks](https://cli.github.com/manual/gh_pr_checks).

Compare each PR and issue criterion with the saved requirements, scope, finding decisions and evidence. Explain which behavior each check exercises. Return READY only when all gates pass and coverage is supported. Return UNKNOWN for insufficient coverage unless a stable blocker applies. Identify what needs rereading after drift.

Report observation time, PR, issue and check URLs, fingerprint, finding IDs, coverage rationale and limitations. Separate observed, inferred and unavailable evidence for local, simulated, provider and production results. Leave the run, checkout and GitHub unchanged. Never dispatch providers, comment, submit reviews, run checks, acquire credentials, publish or merge.
