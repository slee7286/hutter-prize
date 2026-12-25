# Trial: <one decision, one change>

Copy into `research/experiments/<slug>.md`. Use the study slug from `research/next.md` and save the plan's SHA-256 before measuring. Replace the prompts. Freeze the first section before measuring, then append results; don't rewrite the forecast. A retrospective analysis is useful, but is not a preregistered prediction.

## Before measurement

- **Checkpoint:** Record the frozen `<study>:<plan_sha256>` key. Link the finished preregistration in the ledger. Run `python3 -m research.tools.checkpoint register KEY` before measuring, then [checkpoint each tested change](../agent-lab.md#commit-and-push-each-meaningful-change) as it lands.
- **Selection:** [Mode and role](../agent-lab.md#which-decision-is-worth-taking), closest competing decision, why it loses, and any override. If parking before execution, state why now and what would reopen the proposal; do not fill in fictitious measurements.
- **Only if `make cycle` flags a [scout](../delegation.md#one-fresh-perspective-on-a-stall):** Was the idea distinct and feasible? Did it change the choice? At close record what was resolved and the cost, including rejected advice. Mark missing evidence unknown.
- **Rivals:** State two explanations, their different predictions, the decisive observation and units, and what yes vs no changes. Name the known-positive sensitivity check, negative control, held-back evidence and prior use of windows, or explain why inapplicable.
- **For a review:** Map or locked audit? Freeze search scope, comparator, confounds and exclusions. Log queries, dates, missing sources, distinct underlying studies, exact primary locators, contrary findings, replication requirements and one falsifier. Skip inapplicable codec fields.
- **Question and mechanism:** What information is available to the decoder at prediction time? What differs from the closest [previous test](../experiments/README.md)? What result would reverse the decision?
- **Evidence:** Link the exact source revision, path and lines or capture, date, limitations and conflicting evidence. Separate observed facts from proposed mechanisms.
- **Control and scope:** Name the specific receipt and input digests, codec mode, corpus or transform stage, byte ranges, state reset/warm-up and reference. Label exploratory or confirmatory. Freeze which measurements are withheld until the design is fixed.
- **Forecast:** Positive saving = control − candidate, in bytes. Itemize payload, both program copies, models, dictionaries, order, framing, options and other overhead. State a plausible range, optimistic ceiling, effect on the current gap and assumptions. For a diagnostic give a pass condition instead of a savings forecast.
- **Cheapest falsifier:** Name the single arm, exact control reproduction, off/on comparison, invalid-input control, threshold, allowed repeats and what is out of scope. State keep, reject and blocked criteria before looking at results.
- **Execution:** Commands, source/build pins, compiler/profile/flags, hardware, one-core binding, isolation, wall/RAM/scratch caps, run directory, stop condition and permission for any long job. Name the independent verifier and which inputs it alone can see.

## After measurement

- **Receipt and scope:** Link small machine output and raw log location. List all attempted arms, failures and skipped stages. Record program exits, exact byte comparisons, first mismatch or reason incomplete. Report per-window results and denominators, not just a pooled number.
- **Cost:** Actual component and pair bytes separately; null for unmeasured. Phase time, peak memory and disk with measurement method. Record development compute and measured model/tool usage separately; mark missing telemetry unknown, not zero.
- **Decision:** Keep at which gate, reject on which observation, or block on which prerequisite? Compare actual vs forecast on the same basis. Explain surprises and the smallest evidence that would reopen the question. Update the ledger and handoff.
- **Learning:** Record `evidence_level` separately from verdict. For a block, include the stable `blocked_on` slug and `reopen` evidence in the grade. What was resolved, ruled out or made testable, what remains live and did a proxy change sign? Record elapsed minutes, override, repeat block, usage and verification failures for the routing pilot. Refresh the six decision-context rows; retire tested or displaced leads.
- **Required closeout:** [Grade and advance](../agent-lab.md#finish-the-active-study-not-just-its-last-command) with `complete(result)` or `make finish`. Verify the archived plan, result, search decision, replacement and automatic push to `origin/main`, then `make check`. Do not run the new proposal by implication.
