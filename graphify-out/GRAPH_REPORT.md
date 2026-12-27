# Graph Report - agent-review-workflows  (2026-12-27)

## Corpus Check
- 31 files · ~36,308 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 523 nodes · 1530 edges · 23 communities (22 shown, 1 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.51)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3b471511`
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
- render
- reconcile-merges.cjs
- wiki-graph.cjs
- plans.cjs
- validate_pr_body.cjs
- advance
- routing.js
- create_trial.py
- publish-refresh.cjs
- ref_node_fs
- delivery_evidence
- check.cjs
- common.cjs
- accept

## God Nodes (most connected - your core abstractions)
1. `ReviewError` - 64 edges
2. `advance()` - 38 edges
3. `accept()` - 36 edges
4. `main()` - 35 edges
5. `repoRoot()` - 26 edges
6. `reconcile()` - 23 edges
7. `render()` - 22 edges
8. `digest()` - 21 edges
9. `initialize()` - 20 edges
10. `dumps()` - 19 edges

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

## Communities (23 total, 1 thin omitted)

### Community 0 - "review_cli.py"
Cohesion: 0.06
Nodes (41): collections, contextlib, copy, datetime, fcntl, hashlib, jsonschema, math (+33 more)

### Community 1 - "archive-plan.cjs"
Cohesion: 0.18
Nodes (18): archive(), cell(), { cleanCursor }, { digest, repoRoot, slugify, slash, ensureInside, hasSymlinkComponent, atomicWrite, walk }, ensureIndex(), fromArgs(), fs, { inferPlanDate } (+10 more)

### Community 2 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (34): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+26 more)

### Community 3 - "routing.cjs"
Cohesion: 0.12
Nodes (31): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+23 more)

### Community 4 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 5 - "ReviewError"
Cohesion: 0.17
Nodes (22): Exception, assert_claude_auth(), command(), DerivedViewError, github_observation(), initialize(), load_runtime_config(), parse_json() (+14 more)

### Community 6 - "dates.cjs"
Cohesion: 0.15
Nodes (21): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, STATUSES (+13 more)

### Community 7 - "digest"
Cohesion: 0.21
Nodes (16): assert_idle_group(), digest(), dumps(), execute_process(), group_alive(), plan_revision_diff(), prepare_transport(), project_lock() (+8 more)

### Community 8 - "on-merge-sync.cjs"
Cohesion: 0.11
Nodes (39): splitFrontmatter(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery() (+31 more)

### Community 9 - "render"
Cohesion: 0.24
Nodes (20): accepted_research(), agent_candidate(), collapsed_plan(), current_rejection(), dispatch_summary(), effective_profile(), evidence_catalog(), implementation_response_v2() (+12 more)

### Community 10 - "reconcile-merges.cjs"
Cohesion: 0.17
Nodes (17): ref_node_os, collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 11 - "wiki-graph.cjs"
Cohesion: 0.18
Nodes (20): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, ensureInside(), hasSymlinkComponent() (+12 more)

### Community 12 - "plans.cjs"
Cohesion: 0.17
Nodes (21): remoteSlug(), walk(), titleFromBody(), association(), auditedDigests(), candidate(), cleanCursor(), collapseByTitle() (+13 more)

### Community 13 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 14 - "advance"
Cohesion: 0.21
Nodes (25): advance(), agent_provider(), agent_settings(), cli_argv(), codex_startup_failure(), diff_checks_current(), external_submission_config(), extract_response() (+17 more)

### Community 16 - "create_trial.py"
Cohesion: 0.27
Nodes (8): argparse, importlib_util, json, os, pathlib, shutil, subprocess, tempfile

### Community 17 - "publish-refresh.cjs"
Cohesion: 0.09
Nodes (30): ref_node_child_process, changedPaths(), { execFileSync }, files, isMapInput(), mapOnly(), { branch, title, body }, { changedPaths, isMapInput, mapOnly } (+22 more)

### Community 19 - "ref_node_fs"
Cohesion: 0.20
Nodes (11): ref_node_fs, ref_node_http, createServer(), fs, http, listen(), main(), path (+3 more)

### Community 20 - "delivery_evidence"
Cohesion: 0.13
Nodes (21): aggregate(), canonical_collection(), compare_runs(), condition(), delivery_evidence(), evidence_snapshot(), finding_condition(), github_identity() (+13 more)

### Community 21 - "check.cjs"
Cohesion: 0.18
Nodes (17): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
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
} (+9 more)

### Community 22 - "common.cjs"
Cohesion: 0.12
Nodes (20): ref_node_crypto, ref_node_path, { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite } (+12 more)

### Community 23 - "accept"
Cohesion: 0.28
Nodes (21): accept(), assert_fresh(), checks_pass(), collapsed_implementation(), complete_findings(), completion_report(), finding_assessments(), finish_local() (+13 more)

## Knowledge Gaps
- **101 isolated node(s):** `{ execFileSync }`, `files`, `{ execFileSync }`, `{ setTimeout: delay }`, `{ changedPaths, isMapInput, mapOnly }` (+96 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `repoRoot()` connect `common.cjs` to `archive-plan.cjs`, `audit-plan-candidates.cjs`, `routing.cjs`, `dates.cjs`, `on-merge-sync.cjs`, `reconcile-merges.cjs`, `wiki-graph.cjs`, `ref_node_fs`, `check.cjs`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Why does `ReviewError` connect `ReviewError` to `review_cli.py`, `digest`, `render`, `advance`, `delivery_evidence`, `accept`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Why does `git()` connect `audit-plan-candidates.cjs` to `plans.cjs`, `common.cjs`, `dates.cjs`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **What connects `{ execFileSync }`, `files`, `{ execFileSync }` to the rest of the system?**
  _101 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `review_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06423034330011074 - nodes in this community are weakly interconnected._
- **Should `audit-plan-candidates.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.12100840336134454 - nodes in this community are weakly interconnected._
- **Should `routing.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.11553030303030302 - nodes in this community are weakly interconnected._