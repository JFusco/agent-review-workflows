---
status: "implemented"
executed: true
evidence: ["tests/test_draft_eligibility.py"]
source_tool: "repository"
source: "https://github.com/JFusco/agent-review-workflows/issues/153"
topics: ["review-delivery"]
digest: "d3081e6b47549654709df0dcc6004eedf2d50898489a0b9d2aadf6ef1e70b9ea"
---

# Cue the primary conversation after a reviewed repair

Emit a fixed completion cue only for changed, successfully rechecked repairs. Route the invoking conversation to the private drafting procedure. Test the cue and replay suppression with disposable fixtures.
