---
topics: [review-suite-evaluation, review-delivery]
plans: [2026-12-28-improve-the-six-agent-review-skills-463dd79529.md]
issues: ['https://github.com/JFusco/agent-review-workflows/issues/164']
issue: 'https://github.com/JFusco/agent-review-workflows/issues/164'
---
# Verify review evidence and reduce repeated work

A plan review resolved nine findings in one refinement. Baseline fixtures at
`a4f8e00` showed that a changed summary could hide an accepted finding and
that incomplete or mistyped check results could reach completion. The helper
now checks the final artifact and exact persisted receipts before relying on
that evidence. The original review roles, bounds and one writer remain in place.

Each new dispatch builds one scoped snapshot and reuses its schema, catalog
and validated research within that attempt. Git lists literal tracked paths in
one batch. Current check output is present once per packet. Packet version 2
keeps the new prompts and derived schemas separate from historical writer
recovery. Both baseline recovery fixtures resumed with intact receipts.

The six skills route ordinary starts to the relevant instructions. Review
guidance now asks for the smallest sufficient correction, explicit consequences
and a check that exercises the behavior. Synthetic comparisons measure routing,
validation, bytes and local work. They cannot demonstrate better reviewer
judgment. See [validation](../../VALIDATION.md) and the issue-linked PR for
the comparison and its limits.
