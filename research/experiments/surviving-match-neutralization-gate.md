# Does one remaining match input hurt compression?

## Before measurement · 25 December 2026 UTC

`surviving-match-neutralization-gate:d0b6d34e71461225c58872ea793caa8539e659b4e789860ad93ba66aef9b821c`

**Advance / Test.** Keep the [issuing ranking](archive/donor-predictor-pruning-attribution/decision.json). The [historically removed inputs](donor-predictor-pruning-attribution-evidence.md) are absent, but an active match has a falsifiable prediction on a qualified fixture. Measuring packaging overhead first cannot tell whether there is anything to pay it with. A Brainfreeze parent comparison has higher potential magnitude but cannot isolate the donor input; the separate producer issue is unresolved. No additional agent, literature round or held-out observations.

**Pins.** Base `6e3325f0d71a8d8fb6ac42977363da3d5e6287ce`, keyed preflight in `build/surviving-match-neutralization-gate/preflight.json`. Use the [control pins](encoder-control-result.json) and [supervised repeat](packed-eleven-exit-requalification-capture.json), not the lost status. Previously examined intermediate bytes [0,65536), SHA-256 `9fbddcfcb1973957b92e2d5d1fe3c0d3f59fa11d1fbcc788224b166a141b000d`. The terminated body is 5,831 B, `117f71e8a20ae6974092581c9c84fb8c6cf4c9ef2ba9bf781bef29b364414bfd`. Exclude the identical 37 B diagnostic framing. Keep donor length, vocabulary, pretraining, assets, history, seed, update order, arithmetic and flush. Even a free inverse cannot save more than 5,831 B here. No forecast for untouched data or the 100,298,070 B pair before options (93,768,588 B donor; 877,646 B gap, 8,843,960 B conditional).

**Contrast.** First independently addressable, decoder-causal outer match in registration order only. Fix the slot and neutral transform from source before scoring. One scratch build; fixed selector shared by encoder and decoder. Zero only that mixer contribution in the candidate, not the underlying predictor, its updates, random draws or dimensions. Expect useful information (positive candidate minus control bytes) rather than harmful interference (negative); no estimated magnitude. Equal size cannot separate redundancy from quantization. No compute saving tested.

**Checks and decision.** Before scoring require sensitivity to one byte, deliberate corruption and truncation, and rejection of unintended input changes. Record initialization fingerprints, input isolation at first intervention, unchanged disabled inputs, nonneutral substitutions and first changed coding probability. Never demand equal adaptive paths thereafter. Fresh control encode must match the reference including flush. Decode it, then encode and decode the candidate, each in a new isolated process. Separate byte comparisons against the pinned prefix outside the decoders; stat both bodies independently of counters. Pass at ≤5,830 B for separate confirmation only; fail at ≥5,832 B; park at 5,831 B. Block on any missing prerequisite, unaudited initialization, zero effective intervention, control drift, incomplete output, failed inverse, resource or time limit. No variants, repeats or recovery by substitution. Report time and memory separately; selector, decoder and net costs unknown unless measured.

**Budget from registration.** Direct cycle request under the lab contract, local scratch only. Check permission, pins and isolation (4 min); trace (5); prepare (7); four serial phases (12); verify (2). At most 30 min total, one CPU, 8,500 MiB, no swap, 5 GB additional scratch, offline codecs ≤240 s per phase. Stop on insufficiency.

## Slot lock · before scoring

`packed11_requalify.authenticate()` verified the retained release, runner, repeat and inverse; also checked the supervised encode's child/wait and full body against the repeat. `encoder_control.isolation()` passed the empty sandbox probe. Local modifications are confined to an independent ignored clone; no release modification or submission.

On the pinned release source under `src/`, `predictor.cpp:251–276,305–359,436–505` puts `AddWord` before `AddMatch`. Choose `match_models_[0]`, sparse word key `{0}`, limit 200, delta 0.5, map size 2,000,000. Bracket, FXCM (`models/fxcmv1.cpp:93–105,4823–4829`) and direct occupy 1 + 431 + 1 inputs; the first match is **zero-based 433 of 461**, not an internal FXCM expert. `models/match.cpp:17–61` uses prior history and agreement counts; `coder/{encoder,decoder}.cpp` predict before perceiving the revealed bit. Keep `predictor.cpp:645–646,679–680,717–762` updates and dictionary pretraining intact. Fingerprint the actual offsets from `models/indirect.h:40` and pre-intervention vector.

`mixer/mixer-input.cpp:11–25` stores a looked-up logit for `SetInput` but `SetZero` stores exactly 0.0f. Use the latter after assembling the primary vector and before `Mix`; `mixer/mixer.cpp:46–47,82–86` multiplies inputs by weights and uses them again in adaptation. This zeros the selected contribution and its input-dependent gradient without skipping any updates. Do not approximate neutrality by passing 0.5 to the lookup, or compare later weights for equality.

## Matched control

[Build and control receipts](surviving-match-neutralization-gate-control.json) include the command per phase and input manifest. `git apply --check` on the prepared runner, reverse check on the new clone and focused tests passed. The comparator accepted the pinned body, detected a last-byte flip at offset 5,830 and rejected a missing flush. The disabled selector left all 461 primary inputs unchanged on all 524,288 calls. The 5,830 settled bytes agreed with the donor; `cmp` verified all 5,831 bytes against both the repeat and supervised reference. An independent decoder restored all 65,536 prefix bytes (`cmp` and Python equality) and reproduced the whole coding grid. The original run with no retained exit was not used as authority.

## Paired measurement

[Candidate and independent checks](surviving-match-neutralization-gate-capture.json). The first substitution was at bit 0. All 16 indirect offsets and all 461 initial primary inputs matched bitwise before intervention. The only changed float was slot 433, from −0.8498134613 to zero. The harness compared the primary array against its expected copy at every step. The selector made 524,288 nonneutral substitutions in each candidate direction. The first differing coder input came later, at zero-based bit 107 (34,612 → 34,602). Comparing the little-endian 16-bit grids outside the codec found 81,884 different entries in 524,288; each decoder's grid exactly matched its own encoder's.

| Phase | Wall s | Scope CPU s | Scope peak MiB | Output B |
|---|---:|---:|---:|---:|
| Shared diagnostic build | 23.374 | 23.265 | 698.801 | 454,952 |
| Control encode | 25.894 | 25.894 | 5,351.082 | 5,831 |
| Control decode | 25.944 | 25.933 | 5,431.168 | 65,536 |
| Candidate encode | 26.245 | 26.225 | 5,358.230 | 5,831 |
| Candidate decode | 26.244 | 26.253 | 5,427.523 | 65,536 |

The two bodies differ, but `stat` gives 5,831 − 5,831 = **0 B**. Each encoder reported 524,288 bits and 5,830 bytes before a one-byte flush. Each framed stream was 5,868 B. Each decoder received just its own stream, the same executable, dictionary and weights as data mounts, never the prefix or donor. Both `cmp` and direct equality verified the full candidate inverse. Rechecked raw child and wrapper exits, invocation, file digests, slot and grids against the receipts. All five phases exited zero with one pinned CPU, loopback only in a new network namespace, 8,500 MiB cap, no swap or memory events. Final allocated disk plus both simultaneous tmpfs caps was 896,327,680 B. Times describe these instrumented runs, not a speed comparison.

Registration to independent verification took 494 s, including 194 s for the four phases and intervening checks, then 27 s for independent verification (rounded). No retries. No other input scored. The build size is not the charged program delta. Selector, decoder and net package effects are unmeasured.

## Decision · [park](surviving-match-neutralization-gate-result.json)

The forecast of a longer stream missed. Muting this input was not a no-op, but neither harmful interference nor useful information won by even one terminated byte here. A tie can hide offsetting effects or a change smaller than the coding resolution. It does not establish redundancy, justify removing the predictor or warrant a sweep through adjacent slots. Reopen only with independent evidence predicting a resolvable effect on another authorized extent. Keep the paired instrument, not the candidate. No priority override, optional workers, repeated blocker or failed verification. No confirmed net saving.
