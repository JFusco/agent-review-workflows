---
topics: [review-agent-profiles]
issue: 'https://github.com/jfusco/agent-review-workflows/issues/136'
issues: ['https://github.com/jfusco/agent-review-workflows/issues/136']
---

# Use Opus 5.6 High for new reviews

[Issue #136](https://github.com/JFusco/agent-review-workflows/issues/136)
updates the default independent reviewer for plan, diff and implementation
reviews. New runs request `claude-opus-5-6` at high effort. Each recheck
keeps the run’s selected reviewer. The Astra 6.3 High fallback and the
research, coordination and repair settings are unchanged.

[Profile tests](../../tests/test_review_cli.py) verify the defaults and the
review and recheck commands. They also check that a saved Opus 5.5 run
keeps its model after the local override is removed. These tests use
fixtures. Provider availability requires a separate live check.
