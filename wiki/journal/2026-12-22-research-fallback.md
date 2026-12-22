---
topics: [review-agent-profiles, plan-review-protocol]
plans: [2026-12-22-add-a-plan-research-fallback-and-tune-coordination-c82cae40e6.md]
issues: ['https://github.com/jfusco/agent-review-workflows/issues/138']
issue: 'https://github.com/jfusco/agent-review-workflows/issues/138'
---
# Plan research fallback and coordinator effort

The [November refresh](https://github.com/JFusco/agent-review-workflows/issues/102)
selected Sol 6.2 for repairs. The [Astra upgrade](https://github.com/JFusco/agent-review-workflows/issues/127)
preserved effort levels and fallback candidates. That left the coordinator
backup on Sol 6.1 from the original fallback implementation.

[Issue #138](https://github.com/JFusco/agent-review-workflows/issues/138)
selects Astra 6.3 XHigh for routine coordination and retains Astra 6.3 High
for plan research. Both roles can switch independently to Sol 6.2 XHigh.
These are workflow preferences. Comparative quality and cost remain unmeasured.

Ordinary research reuses the helper's recorded fallback procedure. The guarded
research launcher still makes one attempt. Saved runs keep their frozen
profiles, including empty research lists. A local Max pin takes precedence
until removed or updated.

Fixtures in [the research tests](../../tests/test_plan_research.py) exercise
capacity recovery, permission continuity, rejection limits, stale drafts and
saved profiles. [Guarded launch tests](../../tests/test_research_launch.py)
cover the single-attempt boundary. No live provider was called.
