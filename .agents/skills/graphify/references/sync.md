# Sync the shared Graphify map

Run these checks from the repository root. GitHub publishes the map after
mapped changes reach `main`. Skip local rebuilds during routine syncs.

## Before pulling

Let any background hook finish. Run `git status --short --branch --untracked-files=all`.
Proceed on a clean `main` without local commits. If the only changes are
unstaged edits to tracked map files, first [check their origin](#check-saved-map-files).
Leave staged, untracked, mixed or uncertain work intact. Use a separate clean
checkout if you need to inspect the latest map.

## Sync and verify

1. Run `git pull --ff-only`. Stop if it fails or `HEAD` differs from
   `origin/main` afterward. Never force a sync over local work.
2. Run `git status --short`. Expect no output. Do not copy an old snapshot
   back or reapply a stash just because it was saved before the pull.
3. Run `node scripts/graphify/refresh.cjs --check`. Expect `needed=false`.
   This checks coverage of committed source at `HEAD`. It can miss local
   edits, which is why the Git status check matters.

If the command fails, treat coverage as unknown. If it reports `needed=true`, inspect the
[refresh run](https://github.com/JFusco/agent-review-workflows/actions/workflows/graphify-refresh.yml)
and its map PR. If the PR is pending, wait for it to merge and repeat the
sync. To retry a failed refresh, run **Refresh Graphify code map** on `main`.

## Check saved map files

1. Record `git rev-parse HEAD` and every changed path. Copy the files outside
   the checkout and verify each copy against its original with `shasum -a 256`.
2. Find a candidate with `git log --full-history --oneline HEAD -- graphify-out/`.
   Run `git diff --quiet COMMIT -- PATH...` with that commit and **all** affected
   paths. Exit 0 means they match. Exit 1 means they differ. Any other result
   is an error. Keep differences or uncertain files for review.
3. A match alone does not authorize cleanup. Confirm the files are obsolete
   and cleanup is authorized. Recheck `HEAD`, status and hashes for concurrent
   edits. If unchanged, run `git restore --source=HEAD --worktree -- PATH...`
   with only the verified paths. Keep the backup outside the checkout and
   [start again](#before-pulling).
