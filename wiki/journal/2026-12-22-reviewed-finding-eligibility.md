---
topics: [review-delivery]
plans: [2026-12-22-report-draft-eligibility-for-repaired-findings-cc7b975ae1.md]
issues: ['https://github.com/jfusco/agent-review-workflows/issues/148']
issue: 'https://github.com/jfusco/agent-review-workflows/issues/148'
---

# Identify repaired findings without exporting a review

The local caller can request a bounded set of opaque finding references on the
exact reviewed commit before worktree cleanup. The full delivery report includes
source and process evidence that a draft consumer does not need. The new command
keeps those records local and distinguishes a source citation from a cited
passing check. [Disposable fixtures](../../tests/test_draft_eligibility.py)
cover disclosure, stale identity, unchanged findings and retained receipts.
