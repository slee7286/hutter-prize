"""Static trace of the two pinned native paths. Never execute a release file."""

import struct
from pathlib import Path

from .release_assembly import inputs, require, verify


def native(stream, name, magic):
    # Mirrors the two different subtraction expressions in self_extract.h,
    # then the fwrite offsets. Never search for a model signature or payload.
    total = stream.seek(0, 2)
    require(total > 16 and name in ("cmix", "archive9"), "not a native file")
    tail = total - 16
    stream.seek(tail)
    d, o, p, w = struct.unpack("<4i", stream.read(16))
    require(d > 0 and o > 0 and w >= 21, "invalid header sizes")
    if name == "cmix":
        require(p == 0, "compressor declares payload")
        core = total - d - o - w - 16
        model = core + d + o
        extra = {"order": [core + d, model]}
    else:
        require(p > 0, "empty payload")
        core = total - d - w - p - 16
        model = core + d
        extra = {"payload": [model + w, model + w + p]}
    require(core > 0, "invalid code extent")
    spans = {"code": [0, core], "dictionary": [core, core + d], **extra,
             "weights": [model, model + w], "footer": [tail, total]}
    stream.seek(model)
    tag, tensors, tables = struct.unpack("<8sII", stream.read(16))
    require(tag == magic.encode("ascii") and tensors > 0 and 0 < tables <= w - 21,
            "unresolved loader dispatch")
    body = model + 16 + tables
    return {"spans": spans, "order_field": o, "model": {
        "magic": magic, "tensors": tensors, "header": [model, model + 16],
        "tables": [model + 16, body], "range_stream": [body, model + w],
    }}


# These are source references for the manual path analysis, not a claim that
# text matching alone proves control flow. All files are pinned before use.
SITES = {
    "makefile": ["68-78", "87-100"],
    "src/runner.cpp": ["96-115", "149-192", "201-244", "274-301", "836-852", "878-922", "931",
                       "1001-1028", "1046-1097", "1124-1127"],
    "src/readalike_prepr/self_extract.h": ["29-48", "58-96", "99-117", "128-148", "151-205", "217-252"],
    "src/readalike_prepr/article_reorder.h": ["34-40", "68-79", "92-154", "166-176"],
    "src/readalike_prepr/phda9_preprocess.h": ["851", "867"],
    "src/preprocess/preprocessor.cpp": ["18-47", "108-122", "151-155", "245-271"],
    "src/models/fxcmv1.cpp": ["419-432", "4806", "4819-4821"],
    "src/predictor.cpp": ["211-255", "381-383", "479-501", "546-587", "690-713"],
    "src/coder/encoder.cpp": ["14-23"], "src/coder/decoder.cpp": ["20-31"],
    "cpp_infer/src/opt/model_opt.cpp": ["270-271", "549-562"],
    "cpp_infer/src/opt/arena_build.cpp": ["42-61", "74-85"],
    "cpp_infer/src/weights_io.cpp": ["65-80"],
    "cpp_infer/src/weights_io_compressed.cpp": ["281-290", "331-352", "400-426"],
}


def trace():
    frozen = inputs()
    readers = {}
    for group, directory in frozen["sources"].items():
        for unit in SITES:
            verify(frozen, Path(directory) / unit)
        magic = "FX2TFT11" if group == "packed11" else "FX2TFT01"
        for name in ("cmix", "archive9"):
            path = Path(frozen["pairs"][group]) / name
            verify(frozen, path)
            with path.open("rb") as f:
                readers[group + "/" + name] = native(f, name, magic)
    return {"source_lines": SITES, "readers": readers}
