# Graph Report - agent-review-workflows  (2026-12-02)

## Corpus Check
- 31 files · ~34,067 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 506 nodes · 1469 edges · 24 communities (23 shown, 1 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.51)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1cb91ac9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- review_cli.py
- digest
- audit-plan-candidates.cjs
- routing.cjs
- viewer.js
- ReviewError
- dates.cjs
- advance
- on-merge-sync.cjs
- accept
- reconcile-merges.cjs
- wiki-graph.cjs
- plans.cjs
- validate_pr_body.cjs
- main
- routing.js
- create_trial.py
- ref_node_fs
- common.cjs
- serve-graph.cjs
- discover-plans.cjs
- archive-plan.cjs
- ref_node_path
- HandoffResponseError

## God Nodes (most connected - your core abstractions)
1. `ReviewError` - 58 edges
2. `advance()` - 37 edges
3. `accept()` - 35 edges
4. `main()` - 34 edges
5. `repoRoot()` - 26 edges
6. `reconcile()` - 23 edges
7. `render()` - 22 edges
8. `initialize()` - 20 edges
9. `digest()` - 19 edges
10. `target()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `resolveBaseBranch()` --indirect_call--> `candidate()`  [INFERRED]
  scripts/wiki/audit-plan-candidates.cjs → scripts/wiki/lib/plans.cjs
- `verifyBase()` --indirect_call--> `isMapInput()`  [INFERRED]
  scripts/graphify/publish-refresh.cjs → scripts/graphify/map-files.cjs
- `refreshNeeded()` --indirect_call--> `isMapInput()`  [INFERRED]
  scripts/graphify/refresh.cjs → scripts/graphify/map-files.cjs
- `isRefreshPR()` --calls--> `mapOnly()`  [EXTRACTED]
  scripts/graphify/refresh-pr.cjs → scripts/graphify/map-files.cjs
- `main()` --calls--> `archive()`  [EXTRACTED]
  scripts/wiki/apply-plan-audit.cjs → scripts/wiki/archive-plan.cjs

## Import Cycles
- None detected.

## Communities (24 total, 1 thin omitted)

### Community 0 - "review_cli.py"
Cohesion: 0.08
Nodes (42): collections, contextlib, copy, datetime, fcntl, hashlib, jsonschema, math (+34 more)

### Community 1 - "digest"
Cohesion: 0.17
Nodes (22): assert_idle_group(), codex_startup_failure(), digest(), dumps(), execute_process(), group_alive(), load_runtime_config(), plan_revision_diff() (+14 more)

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
Cohesion: 0.18
Nodes (21): Exception, command(), DerivedViewError, external_submission_config(), initialize(), inventory(), plan_response_schema(), project_files() (+13 more)

### Community 6 - "dates.cjs"
Cohesion: 0.15
Nodes (21): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, STATUSES (+13 more)

### Community 7 - "advance"
Cohesion: 0.26
Nodes (17): advance(), agent_candidate(), agent_provider(), agent_settings(), assert_claude_auth(), cli_argv(), diff_checks_current(), extract_response() (+9 more)

### Community 8 - "on-merge-sync.cjs"
Cohesion: 0.07
Nodes (60): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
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
} (+52 more)

### Community 9 - "accept"
Cohesion: 0.18
Nodes (31): accept(), accepted_research(), build_repair_lock(), checks_pass(), collapsed_implementation(), collapsed_plan(), complete_findings(), completion_report() (+23 more)

### Community 10 - "reconcile-merges.cjs"
Cohesion: 0.17
Nodes (17): ref_node_os, collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 11 - "wiki-graph.cjs"
Cohesion: 0.17
Nodes (20): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, remoteSlug(), slash() (+12 more)

### Community 12 - "plans.cjs"
Cohesion: 0.19
Nodes (19): walk(), association(), auditedDigests(), candidate(), cleanCursor(), collapseByTitle(), { digest, git, remoteSlug, walk, slash }, discover() (+11 more)

### Community 13 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 14 - "main"
Cohesion: 0.42
Nodes (12): assert_fresh(), build_parser(), finding_assessments(), finish_local(), local_finalization(), main(), next_artifact(), perform_checks() (+4 more)

### Community 16 - "create_trial.py"
Cohesion: 0.27
Nodes (8): argparse, importlib_util, json, os, pathlib, shutil, subprocess, tempfile

### Community 17 - "ref_node_fs"
Cohesion: 0.12
Nodes (25): ref_node_child_process, ref_node_fs, changedPaths(), { execFileSync }, files, isMapInput(), mapOnly(), { branch, title, body } (+17 more)

### Community 18 - "common.cjs"
Cohesion: 0.18
Nodes (11): ref_node_crypto, crypto, { execFileSync }, fs, path, substantive(), { discover }, main() (+3 more)

### Community 19 - "serve-graph.cjs"
Cohesion: 0.22
Nodes (10): ref_node_http, createServer(), fs, http, listen(), main(), path, { repoRoot, ensureInside } (+2 more)

### Community 20 - "discover-plans.cjs"
Cohesion: 0.32
Nodes (7): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, atomicWrite()

### Community 21 - "archive-plan.cjs"
Cohesion: 0.17
Nodes (19): archive(), cell(), { cleanCursor }, { digest, repoRoot, slugify, slash, ensureInside, hasSymlinkComponent, atomicWrite, walk }, ensureIndex(), fromArgs(), fs, { inferPlanDate } (+11 more)

### Community 22 - "ref_node_path"
Cohesion: 0.25
Nodes (7): ref_node_path, fs, local, path, result, root, { spawnSync }

### Community 23 - "HandoffResponseError"
Cohesion: 0.50
Nodes (4): ContractResponseError, HandoffResponseError, A submitted handoff response failed validation., A response violated the stage contract; read-only stages may correct it once.

## Knowledge Gaps
- **101 isolated node(s):** `{ execFileSync }`, `files`, `{ execFileSync }`, `{ setTimeout: delay }`, `{ changedPaths, isMapInput, mapOnly }` (+96 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `repoRoot()` connect `archive-plan.cjs` to `audit-plan-candidates.cjs`, `routing.cjs`, `dates.cjs`, `on-merge-sync.cjs`, `reconcile-merges.cjs`, `wiki-graph.cjs`, `common.cjs`, `serve-graph.cjs`, `discover-plans.cjs`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Why does `git()` connect `audit-plan-candidates.cjs` to `dates.cjs`, `wiki-graph.cjs`, `plans.cjs`, `common.cjs`, `archive-plan.cjs`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Why does `atomicWrite()` connect `discover-plans.cjs` to `audit-plan-candidates.cjs`, `on-merge-sync.cjs`, `wiki-graph.cjs`, `common.cjs`, `archive-plan.cjs`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **What connects `{ execFileSync }`, `files`, `{ execFileSync }` to the rest of the system?**
  _101 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `review_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07928118393234672 - nodes in this community are weakly interconnected._
- **Should `audit-plan-candidates.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.12477718360071301 - nodes in this community are weakly interconnected._
- **Should `routing.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.11491935483870967 - nodes in this community are weakly interconnected._