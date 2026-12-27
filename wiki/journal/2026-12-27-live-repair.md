---
topics: [review-delivery]
plans: [2026-12-27-keep-a-reviewed-repair-visible-when-logs-are-redirected-113906b3a3.md]
issues: ['https://github.com/jfusco/agent-review-workflows/issues/158']
issue: 'https://github.com/jfusco/agent-review-workflows/issues/158'
---

# Keep the primary chat aware of a reviewed repair

Redirecting ordinary output could hide the completion cue from the only chat
allowed to prepare a private draft. The implementation skill now separates a
one-time event from the command log. The local finalizer matches the changed
finding to its current independent check. The original chat still establishes
relevance and honors the client's permissions.

[Disposable CLI tests](../../tests/test_live_repair.py) cover redirected
completion, no replay, failed channels and unmatched evidence. They use a
synthetic reviewer and make no draft submissions.
