---
topics: [review-agent-profiles]
issue: 'https://github.com/jfusco/agent-review-workflows/issues/130'
issues: ['https://github.com/jfusco/agent-review-workflows/issues/130']
---

# Use Astra 6.2 High for backup review

[Issue #130](https://github.com/JFusco/agent-review-workflows/issues/130)
selects Astra 6.2 High for the independent reviewer fallback in new plan, diff,
and implementation runs. High effort reduces the reasoning budget requested for
backup review. Opus 5.5 High remains the primary reviewer, and Astra 6.3 Max
continues to coordinate. Existing runs retain their frozen candidates.

The deterministic reviewer fallback fixture checks the saved candidate and the
read-only Codex invocation prepared after an eligible Claude failure. The Codex
catalog lists High for Astra 6.2. This change uses configuration and launch
fixtures for verification.

## December 15 correction

[Issue #132](https://github.com/JFusco/agent-review-workflows/issues/132)
supersedes this model choice with Astra 6.3 High for new reviewer fallbacks.
New runs record `gpt-6.3-astra` and `high` in their fallback snapshot.
