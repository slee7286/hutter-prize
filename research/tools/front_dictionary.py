"""Single fixed front-coding arm, with the published dictionary stream codec."""

import tempfile
from pathlib import Path

from .dictionary_repair import receipt, record
from .weight_integration import ROOT, W, box, meta, need


def encode(raw):
    prev = b""
    out = bytearray()
    pos = 0
    while pos < len(raw):
        lf = raw.find(b"\n", pos)
        end = len(raw) if lf == -1 else lf
        word = raw[pos:end]
        k = 0
        while k < min(len(prev), len(word)) and prev[k] == word[k]:
            k += 1
        count = k
        while count >= 128:
            out.append(128 + count % 128)
            count >>= 7
        out.append(count)
        out.extend(word[k:])
        if lf != -1:
            out.append(10)
        prev, pos = word, end + 1
    return bytes(out)


def decode(raw):
    pos = 0
    prev = b""
    out = bytearray()
    while pos < len(raw):
        k = shift = 0
        while True:
            need(pos < len(raw) and shift < 32, "invalid prefix count")
            v = raw[pos]
            pos += 1
            k |= (v % 128) << shift
            if v < 128:
                break
            shift += 7
        need(k <= len(prev), "prefix exceeds previous word")
        lf = raw.find(b"\n", pos)
        end = len(raw) if lf == -1 else lf
        prev = prev[:k] + raw[pos:end]
        out.extend(prev)
        if lf != -1:
            out.append(10)
        pos = end + 1
    return bytes(out)


def main():
    ref = receipt("native-gate-baseline")
    pub = ROOT / "build/late/t-fixed/cmix"
    need(
        meta(pub.read_bytes()) == receipt("dictionary-fresh-result")["published"],
        "wrong codec",
    )
    source = (ROOT / "build/weight-research-src/dictionary/english.dic").read_bytes()
    need(meta(source) == ref["both_recovered_dictionaries"], "wrong dictionary")
    trial = Path(tempfile.mkdtemp(prefix="front-dictionary-", dir=W))
    print(trial, flush=True)
    framed = encode(source)
    fp = trial / "front"
    fp.write_bytes(framed)
    enc = (
        box(
            trial,
            "enc",
            {"cmix": pub, "input": fp},
            ["./cmix", "-c", "input", "stream"],
        )
        / "stream"
    )
    dec = (
        box(
            trial,
            "dec",
            {"cmix": pub, "stream": enc},
            ["./cmix", "-d", "stream", "front"],
        )
        / "front"
    )
    data = dec.read_bytes()
    need(data == framed, "framing changed in codec")
    restored = decode(data)
    saving = ref["embedded_dictionary"]["bytes"] - enc.stat().st_size
    record(
        trial,
        "result.json",
        {
            "source": meta(source),
            "framed": meta(framed),
            "stream": meta(enc.read_bytes()),
            "restored": meta(restored),
            "exact": (source == restored),
            "asset_saving_per_copy": saving,
            "asset_saving_both": 2 * saving,
            "verdict": "integrate" if source == restored and saving > 0 else "reject",
        },
    )


if __name__ == "__main__":
    main()
