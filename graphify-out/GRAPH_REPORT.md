# Graph Report - agent-review-workflows  (2026-12-28)

## Corpus Check
- 31 files · ~37,438 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 530 nodes · 1564 edges · 23 communities (22 shown, 1 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.51)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a2f9cccc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- review_cli.py
- archive-plan.cjs
- audit-plan-candidates.cjs
- routing.cjs
- viewer.js
- ReviewError
- dates.cjs
- digest
- on-merge-sync.cjs
- accept
- reconcile-merges.cjs
- wiki-graph.cjs
- plans.cjs
- repoRoot
- advance
- routing.js
- create_trial.py
- ref_node_fs
- ref_node_path
- serve-graph.cjs
- HandoffResponseError
- common.cjs
- draft_eligibility

## God Nodes (most connected - your core abstractions)
1. `ReviewError` - 66 edges
2. `advance()` - 39 edges
3. `accept()` - 37 edges
4. `main()` - 35 edges
5. `repoRoot()` - 26 edges
6. `reconcile()` - 23 edges
7. `render()` - 22 edges
8. `digest()` - 21 edges
9. `read_json()` - 21 edges
10. `dumps()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `resolveBaseBranch()` --indirect_call--> `candidate()`  [INFERRED]
  scripts/wiki/audit-plan-candidates.cjs → scripts/wiki/lib/plans.cjs
- `verifyBase()` --indirect_call--> `isMapInput()`  [INFERRED]
  scripts/graphify/publish-refresh.cjs → scripts/graphify/map-files.cjs
- `refreshNeeded()` --indirect_call--> `isMapInput()`  [INFERRED]
  scripts/graphify/refresh.cjs → scripts/graphify/map-files.cjs
- `isRefreshPR()` --calls--> `mapOnly()`  [EXTRACTED]
  scripts/graphify/refresh-pr.cjs → scripts/graphify/map-files.cjs
- `main()` --calls--> `repoRoot()`  [EXTRACTED]
  scripts/wiki/apply-plan-audit.cjs → scripts/wiki/lib/common.cjs

## Import Cycles
- None detected.

## Communities (23 total, 1 thin omitted)

### Community 0 - "review_cli.py"
Cohesion: 0.07
Nodes (49): collections, contextlib, copy, datetime, fcntl, hashlib, jsonschema, math (+41 more)

### Community 1 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (26): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+18 more)

### Community 2 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 3 - "routing.cjs"
Cohesion: 0.11
Nodes (30): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+22 more)

### Community 4 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 5 - "ReviewError"
Cohesion: 0.15
Nodes (25): Exception, assert_claude_auth(), command(), DerivedViewError, github_observation(), initialize(), inventory(), load_runtime_config() (+17 more)

### Community 6 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 7 - "digest"
Cohesion: 0.21
Nodes (16): assert_idle_group(), digest(), dumps(), execute_process(), group_alive(), plan_revision_diff(), prepare_transport(), project_lock() (+8 more)

### Community 8 - "on-merge-sync.cjs"
Cohesion: 0.07
Nodes (57): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
  repoRoot,
  walk,
  slash,
  digest,
  hasSymlinkComponent,
}, { spawnSync }, {
  splitFrontmatter,
  scalar,
  list,
  frontmatterProblems,
} (+49 more)

### Community 9 - "accept"
Cohesion: 0.20
Nodes (29): accept(), accepted_research(), build_repair_lock(), collapsed_implementation(), collapsed_plan(), completion_report(), current_rejection(), effective_profile() (+21 more)

### Community 10 - "reconcile-merges.cjs"
Cohesion: 0.16
Nodes (18): ref_node_os, remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest() (+10 more)

### Community 11 - "wiki-graph.cjs"
Cohesion: 0.25
Nodes (14): ensureInside(), slash(), wikiPath(), collect(), frontmatterTarget(), fs, { githubRefs, withoutFencedCode }, kind() (+6 more)

### Community 12 - "plans.cjs"
Cohesion: 0.19
Nodes (19): walk(), association(), auditedDigests(), candidate(), cleanCursor(), collapseByTitle(), { digest, git, remoteSlug, walk, slash }, discover() (+11 more)

### Community 13 - "repoRoot"
Cohesion: 0.18
Nodes (15): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, { discover }, fs (+7 more)

### Community 14 - "advance"
Cohesion: 0.18
Nodes (37): advance(), agent_candidate(), agent_provider(), agent_settings(), assert_fresh(), checks_pass(), cli_argv(), codex_startup_failure() (+29 more)

### Community 16 - "create_trial.py"
Cohesion: 0.27
Nodes (8): argparse, importlib_util, json, os, pathlib, shutil, subprocess, tempfile

### Community 17 - "ref_node_fs"
Cohesion: 0.09
Nodes (33): ref_node_child_process, ref_node_fs, changedPaths(), { execFileSync }, files, isMapInput(), mapOnly(), { branch, title, body } (+25 more)

### Community 18 - "ref_node_path"
Cohesion: 0.25
Nodes (7): ref_node_path, fs, local, path, result, root, { spawnSync }

### Community 19 - "serve-graph.cjs"
Cohesion: 0.22
Nodes (10): ref_node_http, createServer(), fs, http, listen(), main(), path, { repoRoot, ensureInside } (+2 more)

### Community 20 - "HandoffResponseError"
Cohesion: 0.50
Nodes (4): ContractResponseError, HandoffResponseError, A submitted handoff response failed validation., A response violated the stage contract; read-only stages may correct it once.

### Community 22 - "common.cjs"
Cohesion: 0.16
Nodes (12): ref_node_crypto, crypto, { execFileSync }, fs, path, slugify(), substantive(), { discover } (+4 more)

### Community 23 - "draft_eligibility"
Cohesion: 0.17
Nodes (13): build_parser(), complete_findings(), draft_command(), draft_eligibility(), draft_git(), draft_inputs(), draft_response_matches(), draft_stages() (+5 more)

## Knowledge Gaps
- **101 isolated node(s):** `{ execFileSync }`, `files`, `{ execFileSync }`, `{ setTimeout: delay }`, `{ changedPaths, isMapInput, mapOnly }` (+96 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `repoRoot()` connect `repoRoot` to `archive-plan.cjs`, `audit-plan-candidates.cjs`, `routing.cjs`, `on-merge-sync.cjs`, `reconcile-merges.cjs`, `serve-graph.cjs`, `common.cjs`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Why does `ReviewError` connect `ReviewError` to `review_cli.py`, `digest`, `accept`, `advance`, `HandoffResponseError`, `draft_eligibility`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Why does `git()` connect `audit-plan-candidates.cjs` to `dates.cjs`, `reconcile-merges.cjs`, `plans.cjs`, `repoRoot`, `common.cjs`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **What connects `{ execFileSync }`, `files`, `{ execFileSync }` to the rest of the system?**
  _101 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `review_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07137254901960784 - nodes in this community are weakly interconnected._
- **Should `archive-plan.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.12698412698412698 - nodes in this community are weakly interconnected._
- **Should `audit-plan-candidates.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.12477718360071301 - nodes in this community are weakly interconnected._