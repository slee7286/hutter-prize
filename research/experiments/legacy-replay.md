# Replaying the four enwik8 winners

## Full results recovered from the local runs (18 December 2026 audit)

All four retained outputs were exactly 100,000,000 bytes. Each matched the first 100,000,000 bytes of the SHA-256-checked `data/enwik9` by direct comparison. [Run receipts](legacy-full-results.json) preserve the four local `result.json` objects keyed by their directory names. Both PAQ archive hashes and lengths were rechecked against the retained files. These are checks of existing output, not new runs.

| Case | What finished | Archive evidence |
|---|---|---|
| `hp5port` | Linux port, encode and decode | 17,900,994 B; **1,002,592 B larger** than the award archive. The small fixture did not establish full-size equivalence. |
| `hp12any` | Linux variant, encode and decode | 16,381,959 B; matches the archive **length**, not proof of identical bytes or an award-size program. |
| `decomp8` | Original May 2009 archive decoded under Wine | No encoder tested. |
| `phda` | Original 2017 archive decoded | No encoder tested. |

The PAQ runner [unlinked the input](../tools/legacy_replay.py) but reused the working directory. That is a round trip, not independent fresh-directory verification. No result here measures enwik9 or establishes prize eligibility. To recheck an output, require `stat -c %s RUN/work/enwik8` to be exactly `100000000` **and** `cmp -n 100000000 RUN/work/enwik8 data/enwik9` to exit zero. `RUN` is `build/legacy-replay/` plus the corresponding receipt key.

## Original probes and queue selection (before the full runs)

All four original award-size executables were recovered. The two PAQ families passed an 8,192-byte round trip using native variants. The two decoder-only submissions started on their original archives; neither bounded startup test establishes a full decode.

| Winner | Components verified against the [organizer’s results](https://www.hutter1.net/prize/) | Local execution result | Full queue selection |
|---|---|---|---|
| paq8hp5 `-7` | Archived ZIP contains `paq8hp5.exe`, 174,616 B; no compressed enwik8. Historical archive target 16,898,402 B. | The original under Wine encoded the fixture to 2,348 B. Its decode stopped with `WRT tmpfile: Invalid argument`. The Linux port produced the **same archive SHA-256** and decoded to the input hash. | Native port encode + decode; full-size equivalence not yet established. |
| paq8hp12 `-7` | Archived ZIP contains `PAQ8HP12.EXE`, 99,696 B; no compressed enwik8. Target 16,381,959 B. | Original under Wine exited 5 during encode. `paq8hp12any` Linux x64 encoded to 1,816 B and decoded correctly with both supplied dictionaries in the working directory. [Mahoney](https://mattmahoney.net/dc/text.html#1323) reports `-7` compatibility; not independently established for full enwik8 here. | Native `hp12any` encode + decode. Do not count this variant’s binary/dictionaries as the award decompressor. |
| decomp8 (May 2009) | `decmprs8.exe` 16,720 B + `archive8.dat` 15,932,968 B = **15,949,688 B**. April `decomp8b` is a different pair: 16,384 + 15,942,290 B. | `decmprs8.exe Z:\\pkg\\archive8.dat enwik8` under Wine created the 465,211 B temporary dictionary and an empty output before the deliberate 35 s cutoff (124). | Decode original May stream; no encoder in package. |
| phda9 (2017) | `phda` 42,448 B + `compressed_enwik8` 15,242,496 B = **15,284,944 B**. `phda_ram` 42,484 B is an alternative, not part of the scored pair. | `phda /pkg/compressed_enwik8 enwik8` printed progress `0` and created the empty output before the deliberate 6 s cutoff (124). | Decode with original scratch-file decoder. No 2017 encoder in package. |

## Evidence and provenance

Local artifacts are under `build/legacy-replay/`. `manifest.tsv` records bytes and SHA-256 for downloaded packages and extracted members (paths relative to that directory). These are local fingerprints, not publisher signatures. `packages/` retains the containers; `members/<id>/` retains their contents. Sources:

- Original PAQ ZIPs, members 8 and 10: [hp5 snapshot](https://web.archive.org/web/20070622150239id_/http://www.binet.com.ua/~artest/HKCC/paq8hp5.zip), [hp12 snapshot](https://web.archive.org/web/20070622150418id_/http://www.binet.com.ua/~artest/HKCC/paq8hp12.zip). The originals are not the larger Windows executables in the source distributions.
- Mahoney mirror: [hp5 source, 0](https://mattmahoney.net/dc/paq8hp5s.rar), [Georgiev Linux port, 1](https://mattmahoney.net/dc/paq8hp5l.rar), [hp12any, 4](https://mattmahoney.net/dc/paq8hp12any_src.zip), [May winner, 5](https://mattmahoney.net/dc/decmprs8.zpaq), [April predecessor, 7](https://mattmahoney.net/dc/decomp8b.zpaq), [2017 winner, 6](https://mattmahoney.net/dc/HP_2017_October.rar). The Linux hp5 release contains source and a 32-bit object, not a Linux executable. `members/port` is the local x64 build: embedded the supplied LF dictionary using the release build script’s quoted-line format and compiled with `g++ -std=gnu++98 -fpermissive -fwrapv -DNOASM -O2 paq8hp5.cpp -o paq8hp5`. No model edits.
- [Public phda9 ZIP, 9](http://qlic.altervista.org/phda9.zip) retrieved over HTTP (TLS hostname mismatch); this is the later enwik9-era package, **not** evidence of a compatible 2017 encoder. Its readme specifies ~6 GiB for enwik9 and warns against using `C9` on other inputs. General-mode `phda9 C enwik8 archive` on the fixture terminated under the capped scope (return −15); precise cause not established. No full run scheduled for it.
- Windows runtime: portable [Wine 11.22 WoW64](https://github.com/Kron4ek/Wine-Builds/releases/tag/11.22), no host installation or shared Wine prefix. Both architectures of [wibo 1.2.0](https://github.com/decompals/wibo/releases/tag/1.2.0) returned 139 on the three original PE probes; those are runtime failures, not archive-corruption findings.

## Verification and full queue

Reference: first 100,000,000 bytes of `data/enwik9`, SHA-256 `2b49720ec4d78c3c9fabaee6e4179a5e997302b3a70029f30f2d582218c024a8`, MD5 `a1fa5ffddb56f4953e226637dabbb36a`. Both PAQ tests used a file literally named `enwik8`; the runner removed it before extraction so an archiver’s compare-existing-file path cannot masquerade as a decode. The verified fixture SHA-256 was `b4a8bf3f56f0fcabc2a6d8fe6814c266ae9802db1ecd7cc2ae655c310f585d37`.

Probe receipts: `probe-hp5-ansu0qcq` (original), `probe-hp5port-ehpeug5t`, `probe-hp12-miiuvfg_` (original), `probe-hp12any-750_x_yo`, `probe-decomp8-7tdqzdkr`, `probe-phda-7iv_szfa`, `probe-public-y7kw0to4`. Each contains exact argv, log and result JSON. Outer `*.time` RSS describes the wrapper, **not** the codec. The resource limit is enforced by the user scope: `MemoryMax=1800M`, `MemorySwapMax=0`, `AllowedCPUs=7`, plus `taskset -c 7`, nice 19 and idle I/O priority. STARLIT’s observed worker was pinned to CPU 0 (SMT sibling 8); it was not modified. All legacy executables ran unprivileged in `bwrap --unshare-all`, without host networking, home, or repo mounts, and with a private writable working directory.

Full worker command (serial, not four concurrent processes): `python3 research/tools/legacy_replay.py full phda decomp8 hp12any hp5port`. Each phase has a 24-hour cutoff. Results go to distinct `full-<case>-*/result.json` files. `verified` means reconstructed bytes hash to the reference and the decoder exited zero. For PAQ also check `award_size_match`: round-trip success alone does not reproduce a prize size, and size equality alone does not prove archive bit identity. An absent result file is not a pass. Re-running this command starts new work; consult the quiet-job receipt first.
