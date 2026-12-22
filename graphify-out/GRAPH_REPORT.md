# Graph Report - agent-review-workflows  (2026-12-22)

## Corpus Check
- 31 files · ~34,464 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 511 nodes · 1486 edges · 23 communities (22 shown, 1 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.51)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b776ef9c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- review_cli.py
- read_json
- audit-plan-candidates.cjs
- routing.cjs
- viewer.js
- ReviewError
- archive-plan.cjs
- agent_provider
- on-merge-sync.cjs
- render
- reconcile-merges.cjs
- wiki-graph.cjs
- plans.cjs
- validate_pr_body.cjs
- advance
- routing.js
- create_trial.py
- ref_node_fs
- common.cjs
- serve-graph.cjs
- delivery_evidence
- check.cjs
- refresh-issue-state.cjs

## God Nodes (most connected - your core abstractions)
1. `ReviewError` - 60 edges
2. `advance()` - 38 edges
3. `accept()` - 35 edges
4. `main()` - 34 edges
5. `repoRoot()` - 26 edges
6. `reconcile()` - 23 edges
7. `render()` - 22 edges
8. `read_json()` - 20 edges
9. `initialize()` - 20 edges
10. `digest()` - 19 edges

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
Cohesion: 0.08
Nodes (27): collections, contextlib, copy, datetime, fcntl, hashlib, jsonschema, math (+19 more)

### Community 1 - "read_json"
Cohesion: 0.17
Nodes (23): assert_idle_group(), codex_startup_failure(), digest(), dumps(), execute_process(), group_alive(), load_runtime_config(), plan_revision_diff() (+15 more)

### Community 2 - "audit-plan-candidates.cjs"
Cohesion: 0.13
Nodes (31): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+23 more)

### Community 3 - "routing.cjs"
Cohesion: 0.12
Nodes (31): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+23 more)

### Community 4 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 5 - "ReviewError"
Cohesion: 0.22
Nodes (18): Exception, command(), DerivedViewError, initialize(), inventory(), project_files(), ProviderCallError, Acceptance is durable; only its final derived view failed. (+10 more)

### Community 6 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (40): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+32 more)

### Community 7 - "agent_provider"
Cohesion: 0.20
Nodes (14): agent_provider(), agent_settings(), assert_claude_auth(), cli_argv(), external_submission_config(), extract_response(), guard_codex_research(), invocation_session() (+6 more)

### Community 8 - "on-merge-sync.cjs"
Cohesion: 0.17
Nodes (28): slugify(), splitFrontmatter(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository() (+20 more)

### Community 9 - "render"
Cohesion: 0.19
Nodes (25): accepted_research(), agent_candidate(), collapsed_plan(), completion_report(), current_rejection(), dispatch_summary(), effective_profile(), evidence_catalog() (+17 more)

### Community 10 - "reconcile-merges.cjs"
Cohesion: 0.17
Nodes (17): ref_node_os, collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 11 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (25): main(), parse(), { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite } (+17 more)

### Community 12 - "plans.cjs"
Cohesion: 0.18
Nodes (20): digest(), walk(), association(), auditedDigests(), candidate(), cleanCursor(), collapseByTitle(), { digest, git, remoteSlug, walk, slash } (+12 more)

### Community 13 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 14 - "advance"
Cohesion: 0.26
Nodes (26): accept(), advance(), assert_fresh(), build_repair_lock(), checks_pass(), collapsed_implementation(), complete_findings(), diff_checks_current() (+18 more)

### Community 16 - "create_trial.py"
Cohesion: 0.27
Nodes (8): argparse, importlib_util, json, os, pathlib, shutil, subprocess, tempfile

### Community 17 - "ref_node_fs"
Cohesion: 0.12
Nodes (25): ref_node_child_process, ref_node_fs, changedPaths(), { execFileSync }, files, isMapInput(), mapOnly(), { branch, title, body } (+17 more)

### Community 18 - "common.cjs"
Cohesion: 0.09
Nodes (25): ref_node_crypto, ref_node_path, fs, local, path, result, root, { spawnSync } (+17 more)

### Community 19 - "serve-graph.cjs"
Cohesion: 0.22
Nodes (10): ref_node_http, createServer(), fs, http, listen(), main(), path, { repoRoot, ensureInside } (+2 more)

### Community 20 - "delivery_evidence"
Cohesion: 0.14
Nodes (21): aggregate(), canonical_collection(), compare_runs(), condition(), delivery_evidence(), evidence_snapshot(), finding_condition(), github_identity() (+13 more)

### Community 21 - "check.cjs"
Cohesion: 0.20
Nodes (15): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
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
} (+7 more)

### Community 22 - "refresh-issue-state.cjs"
Cohesion: 0.20
Nodes (12): { advanceFence, githubRefs, key }, { execFileSync }, fs, issueRefs(), main(), markClosed(), openThreadLineIndexes(), parseArgs() (+4 more)

## Knowledge Gaps
- **101 isolated node(s):** `{ execFileSync }`, `files`, `{ execFileSync }`, `{ setTimeout: delay }`, `{ changedPaths, isMapInput, mapOnly }` (+96 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `repoRoot()` connect `common.cjs` to `audit-plan-candidates.cjs`, `routing.cjs`, `archive-plan.cjs`, `on-merge-sync.cjs`, `reconcile-merges.cjs`, `wiki-graph.cjs`, `serve-graph.cjs`, `check.cjs`, `refresh-issue-state.cjs`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Why does `git()` connect `audit-plan-candidates.cjs` to `common.cjs`, `wiki-graph.cjs`, `plans.cjs`, `archive-plan.cjs`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Why does `atomicWrite()` connect `wiki-graph.cjs` to `audit-plan-candidates.cjs`, `archive-plan.cjs`, `on-merge-sync.cjs`, `common.cjs`, `refresh-issue-state.cjs`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **What connects `{ execFileSync }`, `files`, `{ execFileSync }` to the rest of the system?**
  _101 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `review_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0812807881773399 - nodes in this community are weakly interconnected._
- **Should `audit-plan-candidates.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.13306451612903225 - nodes in this community are weakly interconnected._
- **Should `routing.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.11553030303030302 - nodes in this community are weakly interconnected._