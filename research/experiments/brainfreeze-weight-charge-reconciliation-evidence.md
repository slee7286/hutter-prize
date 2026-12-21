# Brainfreeze: what the 16-byte discrepancy actually compares

21 December 2026 UTC · [Trial](brainfreeze-weight-charge-reconciliation.md) · [Static file receipt](brainfreeze-weight-charge-reconciliation-files.json)

**The public files add up. The later test does not identify its files.** The two numbers for the parent occur on different rows, not in two sums of the same disclosed components.[6]

## What was verified

The prize counts both programs and any necessary command-line options for execution or compilation.[7]
The parent submission specifies bare `./comp9` on `enwik9` and bare `./archive9` in an otherwise empty directory to write `enwik9_uncompressed`.[30]
Brainfreeze documents the same sequence and identifies parent `35d1957`.[11]
Both document self-extraction without an external model; these are invocation claims, not independent proof of causal decoding or a full round trip.[5][11]

I downloaded each published program as non-executable data, plus each pinned `comp9.args`. I compared `stat` and SHA-256 against the parent file listing, checksums and README, and against the entrant's v1.0 release metadata and README.[12][5][2]
The entrant tag resolved to `dd24b26` at retrieval; the release is not marked immutable, so use the complete content digests in the receipt, not just the tag.[4][2]
Both argument files were empty. These are sums on the authors' declared basis; they are not a ruling on any extra compile-time charges.[5][11]

| Public downloads (B) | Compressor | Self-extractor | Args | Sum |
|---|---:|---:|---:|---:|
| cmix-neif-2.0 | 4,042,564 | 89,346,392 | 0 | 93,388,956 |
| Brainfreeze v1.0 | 3,511,503 | 88,866,386 | 0 | 92,377,889 |
| Parent minus entrant | 531,061 | 480,006 | 0 | **1,011,067** |

The sum of the component differences equals the difference of the sums. The smaller self-extractor does **not** isolate coded text: both code and stored assets may also change. The benchmark submitter rows (.0893 note 119 and .0888 note 135) agree with the file sizes; they need not represent additional independent measurements.[6]

## Where the comparison stops

- **3 December:** Matt Mahoney explicitly gave `89,346,392 + 4,042,564 = 93,388,956` and referred to cloud testing not yet posted to the benchmark.[37]
- **7 December:** the benchmark change log records the addition of note 108 for cmix-neif 2.0.[6]
  In .0893, reading the fixed-width cells under `archive9`, `C size`, `Total` gives **blank, blank, 93,388,972** on the 108 pass row. Note 108 identifies James Bowery's Ryzen 9 5900X, Ubuntu 22.04, Geekbench 5 = 1648; the row gives compression 39.20 h and memory 9755, not component digests or an option breakdown.[6]
- **19 December:** Mahoney's public-comment list uses 93,388,972 for the parent and 92,377,889 for Brainfreeze, without a breakdown.[13]
  Subtracting those figures gives 1,011,083 B, not a second verified file difference.

**Why 16 B is not a bound on the component error.** The total constrains only the sum of three differences. Adding 16 B exclusively to the compressor, archive or arguments would all fit it, as would larger offsetting changes. None is observed. The cloud announcement does not identify the Ryzen files. A different compiler can change both files, according to the parent documentation (§1.7).[5]

There is also a tempting false match: the parent's §1.2 says its timing run had a 16 B footer **instead of 8 B**, a difference of 8 B, and used an earlier 4,072,107 B compressor (29,543 B larger than the release).[5]
That run's 49.18/49.30 h and 9.77/9.75 GiB refer to the earlier build on Google Cloud EPYC 7B13, Geekbench 1284; they cannot identify the note 108 pair.[5]
Brainfreeze reports 51.84 h and 9.69 GiB for compression on cloud EPYC, Geekbench 1292, with decode still in progress in the README.[11]
The later note 122 pass gives 52.03/52.20 h and 9689/9687 on another cloud test, Geekbench 1288. Benchmark memory is approximate MB, not necessarily MiB.[6]
No matched resource or eligibility inference follows.

**Stop at step 2.** Obtain a note 108 record giving the two lengths, digests and option charges, or a tester correction identifying the differing field. Do not infer the test pair from the linked downloads. No physical weight intervals, residuals or payload effects were measured. A comparison restricted to the two hash-pinned public releases would answer a narrower question, not repair the missing test record.

## Reproduction scope

Fetch the receipt URLs with bounded HTTPS GETs (`curl -q -fsSL --proto '=https' --max-time 35 --max-filesize 95000000 -o FILE URL`), never execute them. Compare `stat -c %s`, `sha256sum` and Python `hashlib.file_digest` against the receipt and publisher records. Check the benchmark snapshot digest, then split the .0893 lines 760 and 762 at zero-based columns 34, 46, 60 and 72 from header 752. Preserve empty fields. Repeat using .0888's own header at 677. See notes 108/119/122/135 and change log 12040–12043.[6]

Bounded search for a tester record: checked the submission, December announcements, benchmark, judging-assistant tree and relevant issue titles. No component manifest for note 108 surfaced. No claim of exhaustive absence. The following discovery queries led back to those reports, general documentation or other builds; search snippets did not supply measurements.

- `"93,388,972" cmix neif 2.0 test results archive9 comp9 Hutter prize judging`
- `cmix-neif-2.0 "93388972" 39.20 Hutter test judging assistant output cmix-neif-2.0 16 bytes`
- `"cmix-neif-2.0" "Bowery" Hutter prize 5900X archive9 size results cmix-neif 2.0 archive RYZEN pass test log`
- `site:groups.google.com/g/hutter-prize "cmix-neif" 2.0 tests Bowery 16 bytes October 30 cmix-neif-2.0`
- `site:groups.google.com "Cmix-neif 2.0 has passed" "89346392" "4042564" score`
- `"cmix-neif-2.0" "4,042,580" OR "89,346,408" OR "4042580" OR "89346408" enwik9 compression result`
- `"cmix-neif" "39.20" 5900X James Bowery Dec 2026 Hutter judging results site:github.com OR site:groups.google.com OR site:encode.su OR site:hutter1.net`
- `"cmix-neif-2.0" "Judging" James Bowery results S 16 bytes 93,388,972 judgement report Hutter Prize December results HPJA`
- Hutter Prize group index: `"cmix-neif"`.

## Sources

[2] https://api.github.com/repos/RileyLeff/cmix-neif-brainfreeze/releases
[4] https://api.github.com/repos/RileyLeff/cmix-neif-brainfreeze/tags
[5] https://raw.githubusercontent.com/marwoelk/cmix-neif-2.0/35d1957a5074db802fc134126afc77b76d931761/README.md
[6] https://www.mattmahoney.net/dc/text.html
[7] https://www.hutter1.net/prize/hrules.htm
[11] https://raw.githubusercontent.com/RileyLeff/cmix-neif-brainfreeze/dd24b26ba10332d250e56eb5234a1ffb2b9bf900/README.md
[12] https://marwoelk.de/cmix-neif-2.0
[13] https://groups.google.com/g/hutter-prize/c/cgyR49zT6sk
[30] https://groups.google.com/g/Hutter-Prize/c/BihAbnYZn08
[37] https://groups.google.com/g/hutter-prize/c/Du06DFjdock
