"""Apply the two fixed weight arms to the existing v2 recoder and reader."""

from .weight_tables import ORIG, require, sub

INCLUDE = '#include "weight_context.hpp"\n'
SIDE = """  if (trial::change) {
    u32(trial::tables.size());
    write_bytes(trial::tables.data(), trial::tables.size());
  }
"""


def causal(arm):
    require(arm in ("B", "C"), "unknown context arm")
    return "true" if arm == "C" else "false"


def writer_main(main, arm):
    causal(arm)
    main = sub(main, 'trial::change = !std::strcmp(argv[2], "tables");',
               f'if (std::strcmp(argv[2], "{arm}")) return 2;\n  trial::change = true;')
    main = sub(main, 'trial::change ? "FX2TFT01" : "FX2TFWC2"', f'"FX2TFC0{arm}"')
    return sub(main, SIDE, "")


def writer_header(header, arm):
    # Retain the byte coder and the observer of non-weight bits unchanged.
    prefix, found, body = header.partition("  uint64_t counts[32]{};")
    require(found and body.endswith("}\n}  // namespace trial\n"), "unexpected recoder body")
    return (INCLUDE + prefix + f"  weight_context::encode(enc, data, n, {causal(arm)});\n"
            + "}\n}  // namespace trial\n")


def reader(source, arm):
    source = sub(source, '"FX2TFWC2"', f'"FX2TFC0{arm}"')
    return INCLUDE + sub(source, ORIG, f"weight_context::decode(dec, out, numel, {causal(arm)});")
