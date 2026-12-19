---
name: banks-optimizer
description: Run a timed, multi-agent optimization of a specific task using Karpathy-style experiments, Dr. Codex pillars or a named focus, Ralph retries, five-person MAD panels and visual results. Use when asked to run Banks Optimizer, a Karpathy-style optimization or this full research workflow. Skip ordinary edits, simple performance questions and requests to discuss the method.
---

# Banks Optimizer

The root owns the clock, allocation, evidence, integration and user communication. A delegated worker answers only its assigned question. Never invoke this workflow recursively.

## Open every run with the map and a question

1. Identify the task, target and any requested focus or count. If the target is missing, label the preview “Target pending” and ask for it with the duration. No exploration, agents or target writes yet.
2. Read [the report instructions](references/charts.md). Generate the plan in a new revision directory. Check the task, staffing, focus, cap and allocation against the request. Keep the emitted `Plan SHA256` with the matching preview. **Show** all team PNGs inline on the first call, with a short accessible description and the total. Mark the estimate as conditional. If the user changes inputs, regenerate it before dispatch.
3. **Always ask “How long would you like me to run this optimization, including review and the final report?”** Even if the request supplies a duration, ask “Should I use the requested [duration] for the full run?” Wait for the user's answer. A positive finite duration with units or an unambiguous future deadline is required. No default, silent start or carry-over from a previous run. A continuation of the same approved run keeps its original deadline. After confirmation, record the current revision directory, preview digest and deadline together in the coordinator’s private run contract, separate from the input. A new preview supersedes the old approval. Confirm the revision before resuming.
4. If no focus is given, distribute research effort equally across the six Dr. Codex pillars below. A named focus directs the research team there. “Focus on efficiency” targets the user's actual bottleneck, such as latency, resource use or manual steps. Pick a measurable outcome from context or clarify materially different meanings. Honor custom aspects in the user's words. Split multiple named aspects equally unless the user gives weights. Preserve correctness, permission and regression checks in every mode.

| Pillar | Investigate |
| --- | --- |
| Direction & Architecture | Fit to the goal, boundaries and unnecessary dependencies |
| Quality & Reliability | Failures, maintainability and recovery |
| Safety & Trust | Permissions, sensitive data and reversibility |
| Delivery & Performance | Throughput, latency, resource use and release friction |
| Skills, Reuse & Automation | Repeated work and available tools |
| Evidence & Validation | Measurement quality, controls and counterexamples |

## Count agents and protect the time budget

- **“N agents” means N researchers.** Accept any positive integer. Use 8 researchers when no count is supplied. The coordinator, review panels, critics, retry agents and replacements are separate from that number. State the projected total with the team map. For “10 agents, 30 minutes”, show ten researchers, then confirm the 30-minute budget before dispatch.
- Apply a simultaneous limit by batching. Only an explicit whole-run limit caps all delegates. If only a cap is given, fit up to eight researchers after reserving ten debaters and one critic. For an explicitly exact overall total T, use T−11 researchers and a cap of T if feasible. Preserve any separately specified researcher count. If the constraints conflict, explain the shortfall and ask for the necessary change before dispatch. Never fill spare slots with busywork.
- One cohort repeats experiments. Count **N + 9 per unique escalated issue + 10 debaters + 1–3 fresh critics**, plus any real replacement agents. Count each admitted identity once, including failed assignments. Exclude the coordinating root. Reusing the first panel costs no new identities. Eight researchers normally imply 19–21 distinct delegates, or 28–30 with one escalation. A whole-run cap under 12 cannot cover even one researcher and the mandatory reviews.
- Start a relative duration when the user answers the time question. For an absolute deadline, keep the requested instant. Record both start and deadline once against a real clock and reuse them after any interruption. Include setup, research, all retries, debate, testing, visualization and review. Estimate a defensible reserve for remaining mandatory stages using actual available throughput and task size. Use [admit](references/charts.md) before each batch, retry, integration and review. Supply the current confirmed revision and digest from the private contract. Use only the returned team snapshot for assignments. Never reopen the plan for dispatch. Check the contract is still current and stop on a mismatch or a missing record. The `guard` command only projects costs. Recheck elapsed time on returns. Give workers earlier cutoffs and bound commands, waits and trials by remaining time. Once the reserve is reached, stop exploration and start closeout. Never run out the clock with filler.
- Check fresh-context spawning, original-panel recall, real host capacity, visual rendering and target access. Apply the tighter of the user and host lifetime limits. Batch within the separate concurrency limit. A failed admission is not a completed assignment. Never silently shrink panels, substitute role-play, exceed a cap or promise ongoing background work. If a required stage cannot fit, protect work already verified, show the deficit and ask for a change only if needed. At expiry, stop work, interrupt owned workers, record incomplete stages and report existing evidence. Never imply a time check can preempt an uninterruptible tool.

## Run controlled experiments

Read [review and recovery](references/review.md) before dispatch. Freeze one acceptance contract covering the target **and** the accuracy of both graphics. Record authority, protected data and existing changes, baseline, allowed edits, measurement procedure, direction, units, minimum meaningful effect, regression checks, time, counts and stop conditions. Use a unique private run directory for redacted evidence. Keep the evaluator fixed. If the task is qualitative, freeze observable examples and a rubric instead of inventing a number.

1. Measure the unchanged target. Assign each researcher distinct questions and the shares from the admitted snapshot. For K lenses each researcher has K equal work units and each lens receives N. Split time in proportion to units, counting a single-agent span once. Record actual coverage separately. Save a private receipt for every admission and return as it happens, since a live roster may drop older entries. Bound each trial comparably. Give agents only their scope, permitted evidence, metric, constraints, deadline and return format.
2. Test one hypothesis per trial against the same inputs, resources and evaluator. Researchers can analyze, supply patch text and run authorized non-mutating probes. The root may test reversible candidates in isolated scratch copies when authorized. Protect originals, existing work, tests, secrets and live systems. No target integration before MAD confirmation. Research-only requests stay read-only.
3. Log each attempt with ID, owner, lens, hypothesis, evidence locator, baseline, candidate, cost, guardrails and disposition. Recheck noisy results. Advance the experimental baseline only on reproducible improvement without regressions, or equivalent results with demonstrably simpler work when simplicity was an agreed objective. Discard losing scratch trials. Keep the original baseline for the final comparison. Iterate while useful work fits.
4. Route every evidenced issue a researcher could not solve to the isolated Ralph procedure, even if other research succeeded. Then run the two MAD panels and original-panel confirmation, including for a proposed no-change outcome. Apply only authorized, confirmed changes as root. Rerun protected checks and the integrated measurement. Remove only your own failed changes safely. Never turn a vote into evidence.

## Finish visually

Admit a fresh critic with a wait-only brief. Count that actual identity, reconcile the evidence, then render and freeze every results page **before** the critic starts reviewing. Have the critic check both the run and the images under [review and recovery](references/review.md). After a repair, admit a new critic, count both prior and new identities, rerender and repeat the checks. Verify the delivered files match the reviewed bytes. Show the inspected images inline, one truthful terminal status and a short caption or material caveat. Link the evidence. Include actual totals, unresolved work, regressions and missing stages. Keep detail in the ledger. Never claim a proposed, rejected or unmeasured change as a verified gain.

## Method and provenance

Adapted from [Andrej Karpathy's autoresearch](https://github.com/karpathy/autoresearch) and [experiment instructions](https://github.com/karpathy/autoresearch/blob/master/program.md), [Geoffrey Huntley's Ralph](https://ghuntley.com/ralph/), the six lenses in Dr. Codex 1.3.1 `run-dr-codex-grand-rounds/SKILL.md`, the local MAD protocol and [Matt Shumer's Gauntlet Loop](https://somethingbig.ai/gauntlet-loop). The time limit, independent trios, enlarged panels, staffing and visual weighting are user-specific adaptations. No automatic commits, resets, installations, external writes, deployment or scheduled jobs.
