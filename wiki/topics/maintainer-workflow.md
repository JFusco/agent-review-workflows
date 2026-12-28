# Maintainer workflow

## Commit messages

Use a specific scoped Conventional Commit subject with an action verb and a
subject of at most 50 characters. Add a body when the reason, impact, or tradeoff
is not clear from the diff. Wrap body and footer lines at 72 characters and use
`!` or `BREAKING CHANGE:` for a breaking change. The repository's commitlint
configuration remains the enforcement source; history is not rewritten.

## Code map

Graphify 0.9.36 maps maintained scripts using local AST extraction without
model calls. GitHub publishes the tracked map after mapped changes reach
`main`. Native Git hooks update local previews. An old preview can overwrite
a newer map if a sync blindly restores saved files. The Graphify skill owns
the [safe sync procedure](../../.agents/skills/graphify/references/sync.md).
Caches, machine paths and query memory stay local. Keep `graphify-out/memory/`
empty.

The context wiki is the authority for rationale and change history, and its
graph indexes Markdown only. Graphify's code map does not add wiki graph nodes
or install agent tool hooks.

Tracked by [agent-review-workflows issue 24](https://github.com/JFusco/agent-review-workflows/issues/24).
