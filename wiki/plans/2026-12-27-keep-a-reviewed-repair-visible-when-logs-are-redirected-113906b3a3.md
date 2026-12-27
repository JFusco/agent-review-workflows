---
status: "implemented"
executed: true
evidence: ["tests/test_live_repair.py", "scripts/review_cli.py"]
source_tool: "codex"
source: "https://github.com/JFusco/agent-review-workflows/issues/158"
topics: ["review-delivery"]
digest: "113906b3a34715ea1d54c9069667036f1d92de9c09ec3cb0f2e4d7eb4d43fa9c"
---

# Keep a reviewed repair visible when logs are redirected

1. Emit one content-free event on a dedicated caller pipe when a changed,
   accepted finding passes independent recheck with a current check citation.
2. Teach the original interactive caller to consume that event immediately,
   check the observed behavior and respect the existing client permissions.
3. Use temporary projects and synthetic reviewers to verify redirected
   completion, suppression, lost channels and compatibility with direct callers.
