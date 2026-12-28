---
name: graphify
description: Trace relationships in maintained scripts with Graphify or safely sync the shared code map on main.
---

# Graphify code map

Use Graphify 0.9.36 from the repository root. The shared map is in
`graphify-out/`; `.graphifyignore` limits it to maintained scripts. The map does
not replace wiki history.

- For broad current-code questions, run `graphify query "<question>"`.
  Use `graphify explain "<symbol>"`, `graphify path "<from>" "<to>"`, or
  `graphify affected "<symbol>"` for focused relationships and impact.
- Follow returned file and line references into source. Confirm `INFERRED`
  and `AMBIGUOUS` relationships there. For an exact file or command question,
  inspect source directly; use wiki navigation for rationale and history.
- Before syncing `main` or restoring saved map files, follow the
  [safe sync procedure](references/sync.md). GitHub publishes the shared map.
  Check local changes and source coverage separately.
- For local previews, run `PYTHONHASHSEED=0 graphify update .` in a disposable
  checkout. Native post-commit and post-checkout hooks refresh local output
  in the background. Review output before staging.
- To rebuild a preview without model calls in that checkout, run
  `PYTHONHASHSEED=0 GRAPHIFY_MAX_WORKERS=1 graphify extract . --code-only --force`
  and then `PYTHONHASHSEED=0 graphify update .`.
- On a fresh clone, install dependencies and run `graphify hook install`.
  Verify with `graphify hook status`. The Git hooks and local merge driver
  are native Graphify integrations; no agent tool hooks are installed.
- Keep `graphify-out/memory/` empty. Optional query outcomes belong in
  ignored `graphify-out/local-memory/` via `--memory-dir`.
