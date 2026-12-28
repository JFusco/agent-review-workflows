---
topics: [review-delivery]
plans: [2026-12-27-cue-the-primary-conversation-after-a-reviewed-repair-d3081e6b47.md]
issues: ['https://github.com/jfusco/agent-review-workflows/issues/153']
issue: 'https://github.com/jfusco/agent-review-workflows/issues/153'
---

# Prompt the primary chat when a repair passes recheck

The CLI emits a fixed cue on successful local completion after a changed repair.
The invoking chat checks reproduction and behavioral evidence before any
submission. No review worker receives permission to draft. The
[regression cases](../../tests/test_draft_eligibility.py) exercise one-time
completion and unchanged repairs without a provider.
