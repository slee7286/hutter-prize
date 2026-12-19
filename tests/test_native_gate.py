import unittest
from unittest.mock import patch

from research.tools import repaired_pair as pair
from research.tools.dictionary_repair import receipt
from research.tools.weight_integration import ROOT, meta


class NativeGate(unittest.TestCase):
    ref = ROOT / "research/experiments/hosted-reference/prefix.bin"
    retained = (
        ROOT / "build/wt-integration/repaired-pair-idwsgdsz/check-aguyw_z4/prefix.bin"
    )

    @unittest.skipUnless(retained.is_file(), "local historical capture not installed")
    def test_retained_native(self):
        raw = self.retained.read_bytes()
        self.assertEqual(
            meta(raw),
            receipt("dictionary-repaired-pair-result")["archive_native_prefix"],
        )
        self.assertEqual(pair.native_gate(raw), {"status": "match"})

    def test_mutated(self):
        raw = bytearray(self.ref.read_bytes())
        raw[6] ^= 1
        result = pair.native_gate(raw)
        self.assertEqual((result["status"], result["offset"]), ("differ", 6))

    def test_short(self):
        self.assertEqual(
            pair.native_gate(self.ref.read_bytes()[:-1]), {"status": "incomplete"}
        )

    def test_qualification_must_belong_to_the_pinned_donor(self):
        for field in ("archive", "payload", "qualification", "qualified"):
            with self.subTest(field=field):
                hosted = receipt("hosted-reference/receipt")
                if field == "qualified":
                    hosted[field] = "false"
                else:
                    hosted[field]["sha256"] = "0" * 64

                def load(name, hosted=hosted):
                    if name == "hosted-reference/receipt":
                        return hosted
                    return receipt(name)

                with patch.object(pair, "receipt", load), self.assertRaises(ValueError):
                    pair.native_gate(self.ref.read_bytes())
