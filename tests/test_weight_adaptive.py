import shutil
import subprocess
import unittest
from pathlib import Path

from research.tools import weight_adaptive as adaptive
from research.tools.weight_tables import FLAGS, TOOLS


class WeightAdaptive(unittest.TestCase):
    @unittest.skipUnless(shutil.which("g++"), "requires C++17")
    def test_first_bit_context_and_rescaling(self):
        # Check the actual coder logic without executing any compiled binary.
        probe = r'''
#include "weight_context.hpp"
using namespace weight_context;
constexpr bool counts() {
    Counter a;
    if (a.probability() != 1024) return false;
    a.update(0);
    if (a.probability() != 1365) return false;
    for (int i=0; i<32765; ++i) a.update(0);
    if (a.zero != 16384 || a.one != 1 || a.probability() != 2047) return false;
    Counter b{1, 32766};
    b.update(1);
    return b.zero == 1 && b.one == 16384 && b.probability() == 1;
}
struct Log {
    unsigned p[12]{}, bits[12]{}, n=0;
    constexpr void bit(unsigned prob, unsigned b) { p[n]=prob; bits[n++]=b; }
};
constexpr bool predict() {
    // Offset mapping: 0111, 1110, 0000; last bit of 1110 is coded too.
    int8_t data[] = {0, 7, -7};
    Log base{}, causal{};
    encode(base, data, 3, false);
    encode(causal, data, 3, true);
    if (base.n!=12 || causal.n!=12) return false;
    for (unsigned i=0; i<12; ++i)
        if (base.bits[i]!=unsigned("011111100000"[i]-'0') || base.bits[i]!=causal.bits[i])
            return false;
    return base.p[4]==1365 && causal.p[4]==1024 && base.p[8]==1024 && causal.p[8]==1365;
}
static_assert(counts());
static_assert(predict());
'''
        subprocess.run(["g++", *FLAGS, "-fsyntax-only", "-I", TOOLS, "-x", "c++", "-"],
                       input=probe, text=True, check=True)

    def test_arm_is_explicit_and_table_free(self):
        main = (TOOLS / "main.cpp").read_text()
        for arm in ("B", "C"):
            generated = adaptive.writer_main(main, arm)
            self.assertIn('"FX2TFC0' + arm + '"', generated)
            self.assertNotIn("u32(trial::tables.size())", generated)
            self.assertIn("u32(wf.tensors.size())", generated)
        with self.assertRaises(ValueError):
            adaptive.writer_main(main, "D")

    def test_reader_and_writer_share_only_the_selected_context_rule(self):
        source = '"FX2TFWC2"\n' + adaptive.ORIG
        base = adaptive.reader(source, "B")
        candidate = adaptive.reader(source, "C")
        self.assertIn("decode(dec, out, numel, false)", base)
        self.assertIn("decode(dec, out, numel, true)", candidate)
        header = Path(TOOLS / "transcode.hpp").read_text()
        self.assertIn("encode(enc, data, n, true)", adaptive.writer_header(header, "C"))
        self.assertNotIn("counts[32]", adaptive.writer_header(header, "B"))
