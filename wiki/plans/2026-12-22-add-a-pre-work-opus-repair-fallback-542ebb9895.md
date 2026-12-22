---
status: "implemented"
executed: true
evidence: ["scripts/review_cli.py", "tests/test_repair_launch.py"]
source_tool: "codex"
source: "https://github.com/JFusco/agent-review-workflows/issues/142"
topics: ["writer-startup-recovery", "review-agent-profiles"]
digest: "542ebb98953d1824cce40909689b72ca04d5c1e1a4cdadff4dbf9a77f56d5c53"
---

# Add a pre-work Opus repair fallback

1. Freeze Opus 5.6 High as the single backup for the standard Sol 6.2 XHigh implementation writer. Preserve existing runs, opt-outs, Claude primaries and Codex-only routing.
2. Require an ordinary locked repair with a verified capacity rejection before any writer work. Reuse startup evidence and record the switch before the scoped Claude call. Keep uncertain exits interrupted.
3. Exercise success, rejection, resumption and permission boundaries in disposable fixtures. Update the guide and wiki, verify the delivery, and check the installed profiles after merge.
