import unittest

from research.tools.front_dictionary import decode, encode


class FrontDictionary(unittest.TestCase):
    def test_prefix_and_literal_separators(self):
        raw = b"ant\nants\n\n\r\nZ"
        framed = b"\x00ant\n\x03s\n\x00\n\x00\r\n\x00Z"
        self.assertEqual(encode(raw), framed)
        self.assertEqual(decode(framed), raw)

    def test_multibyte_prefix(self):
        word = b"a" * 130
        raw = word + b"\n" + word + b"\n"
        self.assertEqual(encode(raw), b"\0" + word + b"\n\x82\x01\n")
        self.assertEqual(decode(encode(raw)), raw)
