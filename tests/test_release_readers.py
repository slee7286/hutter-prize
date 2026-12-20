"""A tiny synthetic native footer and model, no release or codec needed."""

import io
import struct
import unittest

from research.tools.release_readers import native


def example(archive, magic=b"FX2TFT11"):
    model = magic + struct.pack("<II", 3, 2) + bytes(2) + b"range"
    extra = b"DATA!" if archive else b""
    footer = struct.pack("<4i", 4, 3, len(extra), len(model))
    return b"code" + b"dict" + (b"" if archive else b"ord") + model + extra + footer


class NativeReader(unittest.TestCase):
    def test_native_inputs_are_independent(self):
        enc = native(io.BytesIO(example(False)), "cmix", "FX2TFT11")
        dec = native(io.BytesIO(example(True)), "archive9", "FX2TFT11")
        self.assertEqual(enc["spans"]["order"], [8, 11])
        self.assertNotIn("order", dec["spans"])
        self.assertNotIn("payload", enc["spans"])
        self.assertEqual(dec["spans"]["payload"], [31, 36])
        self.assertEqual(enc["spans"]["weights"], [11, 34])
        self.assertEqual(dec["spans"]["weights"], [8, 31])
        self.assertEqual(dec["model"]["range_stream"], [26, 31])
        self.assertEqual(dec["model"]["tensors"], 3)

    def test_missing_or_wrong_model_is_not_an_optional_loader(self):
        data = example(True, b"FX2TFT01")
        self.assertEqual(native(io.BytesIO(data), "archive9", "FX2TFT01")["model"]["tables"],
                         [24, 26])
        for raw in (data, example(True)[:-2], example(True)[:-4] + bytes(4), bytes(12)):
            with self.assertRaises(ValueError):
                native(io.BytesIO(raw), "archive9", "FX2TFT11")
        with self.assertRaises(ValueError):
            native(io.BytesIO(example(True)), "cmix", "FX2TFT11")
