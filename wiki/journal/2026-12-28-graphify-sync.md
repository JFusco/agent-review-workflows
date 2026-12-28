---
topics: [maintainer-workflow]
issue: 'https://github.com/jfusco/agent-review-workflows/issues/169'
issues: ['https://github.com/jfusco/agent-review-workflows/issues/169']
---

# Preserve local work when syncing the Graphify map

Copying an older map over a current checkout reproduced five modified files
and changed the coverage result from `needed=false` to `needed=true` in a
disposable clone. A clean fast-forward preserved the published map. Changing
only the report left coverage at `needed=false` while Git showed the edit.

The README and [Graphify skill](../../.agents/skills/graphify/SKILL.md) now
share one sync procedure. It separates local change detection from committed
source coverage and requires a verified backup before authorized cleanup.
The refresh workflow, local hooks and tracked map are unchanged.

See [issue 169](https://github.com/JFusco/agent-review-workflows/issues/169)
and the [maintainer workflow](../topics/maintainer-workflow.md).
