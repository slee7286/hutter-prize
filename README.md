# Hutter Prize compression lab

Start with [the current result and next decision](research/README.md). The lab has a measured `fx2-cmix-T` rebuild with a **reused** compressed corpus stream, not a verified new enwik9 score. [Experiment history](research/experiments/README.md) separates package changes, failed ideas, compatibility repairs and historical replays.

## One prompt per decision

Run `make prompt` once and send its output to the agent whenever you want another [autonomous cycle](research/agent-lab.md#one-autonomous-cycle). The same message works after the plan changes. `make cycle` reads local state and tells the agent whether to recover, resume or evaluate the proposal. Neither command launches work, spends on search or changes files. The agent does the research; there is no unattended loop. A justified decision to park a stale plan and replace it counts as one cycle.

## Offline first

From the repository root on Linux with Python 3.11+ and Make:

- `make status` (also `make`) checks the tracked receipts and prints the byte budget. No downloads, builds or codec runs.
- `make check` adds regression tests and checks that every experiment note and result is reachable. Tests requiring retained local data skip when absent.
- `make preflight` adds the active study's [readiness checks](research/agent-lab.md#one-authorization-one-study). No codec, model or search runs. `make goal` **prints** an optional Hermes `/goal` contract pinned to this plan; submitting it starts work immediately.
- `python3 -m research.tools.research_status --pair PATH` additionally rehashes both files and their embedded components. Supply one retained `packed11-release-*` directory, not its `src/`. This checks identity, not execution.
- `make baseline` explicitly opts into the [enwik9 download](https://mattmahoney.net/dc/textdata.html) if missing. It checks the downloaded size and MD5, then round-trips the first MiB with gzip. This is a sanity test, not a competitive baseline.

Keep `data/enwik9` read-only. `build/` holds local artifacts, including irreplaceable run outputs; a fresh checkout does not contain them. Don't clean it to start a new trial. Read the [lab protocol](research/agent-lab.md) and [delegation policy](research/delegation.md) before running experimental code.

## During an authorized experiment

The integrator [checkpoints each meaningful change](research/agent-lab.md#commit-and-push-each-meaningful-change): preregistration before measurement, each tested implementation or fix, independent evidence, then the grade and next proposal. The checkpoint action tests the selected files against a clean checkout, commits, pushes and verifies `origin/main`. It does not watch files. Final grading triggers the last checkpoint automatically.

## After each graded experiment

If the same missing fact blocks progress again or three studies in a row are blocked, the closeout hook can ask [one fresh worker](research/delegation.md#one-fresh-perspective-on-a-stall) for a falsifiable alternative. It shares the existing economy allowance and cannot run a study or choose the winner.

The [active proposal](research/next.md) is not a queue. The final grader calls `research.tools.handoff.complete(result)`; when recording a grade by hand, the integrator runs `make finish` as part of [closing the study](research/agent-lab.md#finish-the-active-study-not-just-its-last-command). This **online** step searches for alternatives, ranks three, saves the exact outgoing proposal in [experiment history](research/experiments/archive/README.md), and writes one new proposal. No experiment starts automatically. `make status` and `make check` stay offline and reject pending grades or broken history.
