# Graph Report - agent-review-workflows  (2026-12-22)

## Corpus Check
- 31 files · ~35,906 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 522 nodes · 1523 edges · 24 communities (23 shown, 1 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.51)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `03eaf9bd`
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
- ref_node_fs
- ref_node_path
- serve-graph.cjs
- delivery_evidence
- check.cjs
- common.cjs
- accept

## God Nodes (most connected - your core abstractions)
1. `ReviewError` - 64 edges
2. `advance()` - 38 edges
3. `accept()` - 35 edges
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
- `main()` --calls--> `repoRoot()`  [EXTRACTED]
  scripts/wiki/apply-plan-audit.cjs → scripts/wiki/lib/common.cjs

## Import Cycles
- None detected.

## Communities (24 total, 1 thin omitted)

### Community 0 - "review_cli.py"
Cohesion: 0.07
Nodes (37): collections, contextlib, copy, datetime, fcntl, hashlib, jsonschema, math (+29 more)

### Community 1 - "read_json"
Cohesion: 0.22
Nodes (15): assert_idle_group(), codex_startup_failure(), dispatch_summary(), execute_process(), group_alive(), invocation_session(), ProviderCallError, A capacity failure. Repair additionally requires proof of a pre-session… (+7 more)

### Community 2 - "audit-plan-candidates.cjs"
Cohesion: 0.13
Nodes (31): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+23 more)

### Community 3 - "routing.cjs"
Cohesion: 0.11
Nodes (30): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+22 more)

### Community 4 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 5 - "ReviewError"
Cohesion: 0.29
Nodes (16): Exception, assert_claude_auth(), command(), initialize(), load_runtime_config(), research_writable_roots(), resolve_agent_profile(), resolve_cli() (+8 more)

### Community 6 - "archive-plan.cjs"
Cohesion: 0.08
Nodes (42): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+34 more)

### Community 7 - "digest"
Cohesion: 0.21
Nodes (15): digest(), dumps(), inventory(), plan_revision_diff(), prepare_transport(), project_files(), project_lock(), Derive a lossless readable view; the canonical prompt remains authoritative. (+7 more)

### Community 8 - "on-merge-sync.cjs"
Cohesion: 0.10
Nodes (44): fieldSpan(), keyPattern(), list(), parseListLiteral(), scalar(), splitFrontmatter(), advanceFence(), closingIssues() (+36 more)

### Community 9 - "render"
Cohesion: 0.29
Nodes (15): accepted_research(), agent_candidate(), collapsed_implementation(), completion_report(), effective_profile(), evidence_catalog(), packet(), primary_provider() (+7 more)

### Community 10 - "reconcile-merges.cjs"
Cohesion: 0.17
Nodes (17): ref_node_os, collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 11 - "wiki-graph.cjs"
Cohesion: 0.25
Nodes (13): slash(), wikiPath(), collect(), frontmatterTarget(), fs, { githubRefs, withoutFencedCode }, kind(), normalizeWikiRoot() (+5 more)

### Community 12 - "plans.cjs"
Cohesion: 0.18
Nodes (20): digest(), remoteSlug(), walk(), association(), auditedDigests(), candidate(), collapseByTitle(), { digest, git, remoteSlug, walk, slash } (+12 more)

### Community 13 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 14 - "advance"
Cohesion: 0.22
Nodes (27): advance(), agent_provider(), agent_settings(), assert_fresh(), cli_argv(), diff_checks_current(), external_submission_config(), extract_response() (+19 more)

### Community 16 - "create_trial.py"
Cohesion: 0.27
Nodes (8): argparse, importlib_util, json, os, pathlib, shutil, subprocess, tempfile

### Community 17 - "ref_node_fs"
Cohesion: 0.12
Nodes (25): ref_node_child_process, ref_node_fs, changedPaths(), { execFileSync }, files, isMapInput(), mapOnly(), { branch, title, body } (+17 more)

### Community 18 - "ref_node_path"
Cohesion: 0.14
Nodes (13): ref_node_path, fs, local, path, result, root, { spawnSync }, substantive() (+5 more)

### Community 19 - "serve-graph.cjs"
Cohesion: 0.21
Nodes (11): ref_node_http, ensureInside(), createServer(), fs, http, listen(), main(), path (+3 more)

### Community 20 - "delivery_evidence"
Cohesion: 0.13
Nodes (22): aggregate(), canonical_collection(), compare_runs(), condition(), delivery_evidence(), draft_checks(), evidence_snapshot(), finding_condition() (+14 more)

### Community 21 - "check.cjs"
Cohesion: 0.21
Nodes (11): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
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
} (+3 more)

### Community 22 - "common.cjs"
Cohesion: 0.12
Nodes (22): ref_node_crypto, main(), parse(), { collect, resolveWikiLink, kind }, connections(), fs, main(), path (+14 more)

### Community 23 - "accept"
Cohesion: 0.23
Nodes (18): accept(), checks_pass(), collapsed_plan(), complete_findings(), current_rejection(), DerivedViewError, helper_owned_definitions(), implementation_response_v2() (+10 more)

## Knowledge Gaps
- **101 isolated node(s):** `{ execFileSync }`, `files`, `{ execFileSync }`, `{ setTimeout: delay }`, `{ changedPaths, isMapInput, mapOnly }` (+96 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `repoRoot()` connect `common.cjs` to `audit-plan-candidates.cjs`, `routing.cjs`, `archive-plan.cjs`, `on-merge-sync.cjs`, `reconcile-merges.cjs`, `ref_node_path`, `serve-graph.cjs`, `check.cjs`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Why does `ReviewError` connect `ReviewError` to `review_cli.py`, `read_json`, `digest`, `render`, `advance`, `delivery_evidence`, `accept`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Why does `git()` connect `audit-plan-candidates.cjs` to `ref_node_path`, `plans.cjs`, `common.cjs`, `archive-plan.cjs`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **What connects `{ execFileSync }`, `files`, `{ execFileSync }` to the rest of the system?**
  _101 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `review_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06882591093117409 - nodes in this community are weakly interconnected._
- **Should `audit-plan-candidates.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.13306451612903225 - nodes in this community are weakly interconnected._
- **Should `routing.cjs` be split into smaller, more focused modules?**
  _Cohesion score 0.11491935483870967 - nodes in this community are weakly interconnected._