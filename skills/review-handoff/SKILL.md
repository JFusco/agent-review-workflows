---
name: review-handoff
description: Dispatches the next authorized stage of an existing plan, implementation, or diff review run. Use for a single review-chain handoff.
---

# Hand off one review stage

Use an existing run directory supplied by the user or unambiguously identified in the conversation. Ask for the run when missing or ambiguous; never select the latest run automatically. This skill does not start a review or prepare general-purpose handoff prose.

Read [Resolve the helper](references/cli.md#resolve-the-helper) and [Single-stage handoff](references/cli.md#single-stage-handoff). That section defines all approved launch guards and fallback limits.

Inspect `status RUN`. For a ready, authorized stage use only `step RUN` with the frozen configuration. Respect the conversation's permissions. Never launch repair in Plan mode. Add no judgment or instructions to the packet. Do not use `run`, direct provider calls or external coordination.

Stop after one provider stage and any eligible ordinary local tail. Guarded host steps defer local completion and repair checks to the sandbox. If output is lost inspect status only. For non-ready runs or errors report the blocker and link [recovery](references/cli.md#recovery). Never retry, replay a writer, reconcile or decide for the user.

If local completion emits “Private draft candidate”, the primary interactive chat follows the [reviewed repair procedure](references/cli.md#reviewed-repair-procedure) before returning. This never starts another review stage.

Return the attempted stage (or that none was dispatched), resulting status, any blocker, and the existing `handoff.md` link. Distinguish completion of one stage from completion of the review.
