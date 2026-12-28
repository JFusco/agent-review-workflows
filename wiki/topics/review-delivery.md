---
issues: ['https://github.com/JFusco/agent-review-workflows/issues/53', 'https://github.com/JFusco/agent-review-workflows/issues/62', 'https://github.com/JFusco/agent-review-workflows/issues/164']
---
# Review delivery

A clean summary requires a matching terminal artifact, even for an empty or
entirely rejected finding list. Validate current check identity, typed results
and stored evidence. A successful ordinary retry can share an ID with a
failed attempt. Private draft eligibility still rejects conflicting outcomes.
Coverage is a separate judgment about the behavior each check exercised.

The opt-in `review-delivery` skill assesses one explicit GitHub PR against a
terminal implementation or diff review. The `delivery-evidence` helper collects the
PR, every explicitly linked issue, required checks, run requirements, finding
decisions, local receipts, and nested `verify-target` identity. The invoking
conversation evaluates semantic requirement coverage. It returns READY, BLOCKED, or UNKNOWN with cited evidence;
it does not change the run, project, or GitHub.

The read-only `verify-target` helper proves local identity using the terminal
accepted artifact, current scoped files, saved full check-context inventory,
clean checkout, Git ancestry, and changed-path scope. A matching target alone
does not prove hosted PR readiness. Unrelated files in the original review
context can prevent transfer of its check evidence to a clean PR checkout;
the existing local review remains valid, but a fresh review is required for
delivery evidence. This adds no provider stage, model profile, or writer.

Issue #62 batches mechanical collection into one read-only command, retaining
raw evidence, source references, unavailable reasons, and PASS/BLOCKED/UNKNOWN
conditions. It rereads hosted and local inputs without polling; changed evidence
invalidates the assessment as UNKNOWN even when a prior sample blocked. Stable
known blockers take precedence over missing evidence. Mechanical PASS alone
never establishes semantic coverage or READY. The
[delivery procedure](../../references/delivery.md) owns exact gate mappings.
Current local receipts need one exact on-disk match despite retained same-ID
history. Both hosted check observations are validated, and detected nested
checkout drift also invalidates the combined observation as UNKNOWN while
preserving the identity report.
No provider, check execution, credential acquisition, or project/run/GitHub write
is part of collection.

The separate [draft eligibility command](../../references/cli.md#check-repaired-findings-for-a-private-draft)
uses one named local run and the matching clean worktree. It identifies findings
that survived adjudication, changed during repair and passed independent recheck.
Only opaque references and evidence kinds leave the helper. Source inspection
and successful checks cannot alone establish behavioral reproduction. The
calling application owns any proposed text, user review and later reuse.

On version 3 implementation completion, the original interactive chat takes the
[reviewed repair signal](../../references/cli.md#reviewed-repair-procedure)
on a dedicated pipe so redirected logs cannot bury it. The repair ledger binds
content changes to accepted findings. The selected independent reviewer must
cite a current passing check on the same finding and revision. Direct callers
without the pipe retain their original text cue. Neither route replays on
status reads or a completed run. A lost signal leaves the review intact.

Only the invoking primary may propose a private draft after establishing the
actual failure, correction and behavioral result under its client's rules.
The signal contains no finding details and cannot confirm a draft or grant
permission to save or share one.
