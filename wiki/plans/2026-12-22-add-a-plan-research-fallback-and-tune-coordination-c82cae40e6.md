---
status: "implemented"
executed: true
evidence: ["scripts/review_cli.py", "tests/test_plan_research.py"]
source_tool: "codex"
source: "https://github.com/JFusco/agent-review-workflows/issues/138"
topics: ["review-agent-profiles"]
digest: "c82cae40e64fec254660b5f1bb5c29cd4989e088ce104ae38a74190185b6bbb1"
---

# Add a plan research fallback and tune coordination

1. Set the coordinator to Astra 6.3 XHigh in all three modes and retain Astra 6.3 High for research. Give each role a Sol 6.2 XHigh fallback for new runs.
2. Reuse the existing recorded fallback mechanism for ordinary research. Require Codex, the same isolated permissions, and a validated research brief. Preserve guarded launch limits, saved profiles and the writer boundary.
3. Test capacity recovery, rejection, exhaustion, frozen overrides and legacy settings with fixtures. Update profile documentation and verify the installed overrides before delivery.
