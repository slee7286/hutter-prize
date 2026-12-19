# Requalify the packed11 prefix encoder

## Before measurement · 19 December 2026

Frozen `packed-eleven-exit-requalification:20af9ea4e96a5066bb21c67c063232e9977b2619c38b55993fe3296a5f363567`. The [previous study](encoder-control.md) lost the first child exit. Count only its authenticated repeat and one new unchanged encode. This checks a prerequisite for predictor work; it does not measure savings or change the 100,298,070-byte pair.

- Recheck the [frozen manifest](encoder-control-result.json), including the diagnostic build, SHA-pinned retained supervisor, raw statuses, both wrapper waits, mounts, source patch, dictionary, model, profile, independent [hosted prefix](hosted-native-prefix.md), donor payload and inverse. Recheck the byte-flip and truncation controls. No rebuild or decode.
- Run exactly `./codec encode` once in a fresh offline, unprivileged Bubblewrap environment without home. Same cold start and dictionary pretraining, `.dict`, `.tfweights`, 205-symbol header and 586,459,020-byte initialization; raw `[0,65536)` once MSB first. The external grader alone sees the archive and references. Preserve independent wrapper wait and final child status as specified by the [Bubblewrap manual](https://manpages.debian.org/testing/bubblewrap/bwrap.1.en.html). Use CPU 0, 8,500 MiB memory, no swap, 240 seconds for the encoder, 5 GB additional scratch with capped tmpfs and allocated-block monitoring, 20 minutes total. No retries.
- Require two distinct successful executions, 524,288 actual bits and 5,830 settled bytes per capture, exact donor equality excluding termination, identical complete 5,831-byte bodies including termination and binding to the prior independent inverse. Fail on a confirmed codec error, incorrect counts or bytes; block on missing evidence, resource cutoff or ambiguous termination. Never infer a lost exit from matching bytes.
- Local trial: `build/wt-integration/packed-eleven-exit-requalification-oE246baj/`. The keyed preflight covers plan history only. Perform the input and supervision checks separately before execution.

## Observations · 19 December 2026

The interrupted preparation left a preflight and a rejected patch, not a codec attempt. On renewed authorization the same keyed preflight matched byte for byte. The [grader](../tools/packed11_requalify.py) authenticated the retained build, repeat, donor, inputs and inverse against the frozen manifest. The [supervisor](../tools/supervised_encode.py) ran exactly one new `./codec encode` with those five read-only inputs, without a rebuild, decode or retry. The [capture](packed-eleven-exit-requalification-capture.json) records the invocation, raw status events, wait evidence, resource samples summarized by peak, file digests and comparisons.

| Encode | Child / wrapper exit | Bits | Settled bytes matching donor | Flushed body | Wall time |
|---|---|---:|---:|---:|---:|
| Authenticated repeat | 0 / 0 | 524,288 | 5,830 | 5,831 B | 25.751 s |
| New isolated run | 0 / 0 | 524,288 | 5,830 | 5,831 B | 25.535 s |

The original counter increments once per encoded bit and records the emitted length before flush. The grader read the counts and files independently. GNU `cmp` matched the settled span at byte offset 3,225,621 in the pinned `t-fixed/archive9` and both entire flushed bodies, including the final byte that is **not** compared against a continued donor. No first difference. The new body with the diagnostic header reproduced the [previous inverse input](encoder-control-stream.bin) exactly. The retained isolated inverse matched all 65,536 [reference bytes](hosted-reference/prefix.bin). Rechecking the negative controls found the flipped byte at zero-based offset 5,829 and rejected the truncated body as incomplete.

Bubblewrap 0.11.1 ran unprivileged with only loopback, no home, CPU 0, 8,500 MiB memory and zero swap. New scope peak: 5,608,226,816 B; no memory events. The workspace and temporary filesystem had hard limits of 512 and 16 MiB. The grader sampled allocated blocks 992 times, observing a combined maximum of 1,527,808 B, not a continuous high-water mark. The retained trial used 823,296 B on disk after measurement. Before execution a synthetic sparse file occupied 8,192 B despite a 14,680,064,001 B logical length. A synthetic exit of 7 was rejected; missing and conflicting exits were also rejected in tests. Neither probe ran a codec.

## Decision: pass on the frozen prefix

The [grade](packed-eleven-exit-requalification-result.json) counts only the retained repeat and the new run. The lost first exit remains unknown. This meets the preregistered correctness threshold, so a separately authorized predictor comparison can use this fixture. Any changed stream needs a fresh isolated inverse. There was no predictor change, full replay or new measurement of the 100,298,070-byte pair. The gap before options remains 877,646 B.
