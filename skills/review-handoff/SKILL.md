---
name: review-handoff
description: Dispatches the next authorized stage of an existing plan, implementation, or diff review run. Use for a single review-chain handoff.
---

# Hand off one review stage

Use an existing run directory supplied by the user or unambiguously identified in the conversation. Ask for the run when missing or ambiguous; never select the latest run automatically. This skill does not start a review or prepare general-purpose handoff prose.

Read [Single-stage handoff](references/cli.md#single-stage-handoff) for the command sequence and resolve the installed helper and interpreter as described at the top of that reference. Use its linked Claude login procedure when the sandbox hides the host login.

Respect the invoking conversation's permissions and mode. Do not dispatch an implementation repair from Plan mode. The existing run must already authorize the stage and repair scope; the skill adds no authority.

Inspect `status RUN`. When ready and authorized, dispatch at most one provider stage with `step RUN`, using the frozen CLI role configuration and recorded fallback policy, including the [pre-session repair restriction](references/cli.md#repair-fallback). A step may try the remaining frozen candidates within that stage, without advancing another stage. Use only the CLI procedure's explicit host launch guards when authorized: Claude reviewer-only, one ready Codex read-only attempt, or one locked sandboxed repair writer. Do not use `run`, external-coordinator flags, or direct provider calls. The helper supplies the canonical packet and stage-specific response schema and selects the receiving agent; do not summarize or rewrite its input.

An ordinary step also completes an eligible version-3 local finalization tail. Guarded host steps defer any local tail; an accepted guarded repair also defers post-repair checks to sandbox continuation. Stop after the attempt and any ordinary local tail, even if another provider stage is ready. A `reported` diff run is terminal. The documented Claude auth preflight may continue with one guarded host reviewer step while the stage remains ready. For any other non-ready status or error, report it and link [Recovery](references/cli.md#recovery); do not retry, recover startup, reconcile, submit judgments, or decide for the user. If command output is incomplete, inspect `status RUN` without replaying the step.

If local completion emits “Private draft candidate”, the primary interactive chat follows the [reviewed repair procedure](references/cli.md#reviewed-repair-procedure) before returning. This never starts another review stage.

Return the attempted stage (or that none was dispatched), resulting status, any blocker, and the existing `handoff.md` link. Distinguish completion of one stage from completion of the review.
