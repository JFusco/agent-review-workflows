---
issue: 'https://github.com/jfusco/agent-review-workflows/issues/122'
topics: [review-agent-profiles]
plans: [2026-12-02-fix-primary-reviewer-routing-for-issue-122-3acbcc0559.md]
issues: ['https://github.com/jfusco/agent-review-workflows/issues/122']
---
# Select the primary independent reviewer

Issue #122 reproduced a ready plan run with a GPT reviewer model frozen under Claude.
The reproduction stopped at startup before any provider call.
New runs resolve the primary reviewer at creation in all three review modes.
A Codex-only run can reach review and recheck with Claude absent. The CLI
procedure documents family inference, alias handling and provider defaults.

The plan research and review CLI fixtures exercise frozen routing, fallback,
isolated sessions, provider-specific efforts and legacy profiles.
