import base64
import unittest
from pathlib import Path

from secam import load, patch, simulate


class ColorTests(unittest.TestCase):
    def test_only_three_bits(self):
        source = bytes(range(256))
        groups = [{"offsets": [i]} for i in range(256)]
        for target in range(0, 16, 2):
            output = patch(source, groups, [target] * 256)
            for old, new in zip(source, output):
                self.assertEqual((old ^ new) & 0xf1, 0)
                self.assertEqual(new & 14, target)
        for invalid in [1, 16, -2, True, "2"]:
            with self.assertRaises(ValueError):
                patch(source, groups, [invalid] * 256)

    def test_pal(self):
        # 6507: three VSYNC lines, COLUBK = $57, two WSYNC loops.
        rom = bytearray(4096)
        code = bytes.fromhex("78 d8 a9 02 85 00 85 02 85 02 85 02 a9 00 85 00 "
                             "85 01 a9 57 85 09 a2 ff 85 02 ca d0 fb a2 36 "
                             "85 02 ca d0 fb 4c 02 f0")
        rom[:len(code)] = code
        rom[-4:] = bytes.fromhex("00 f0 00 f0")
        p = dict(standard="PAL", shots={40: "Background"}, keys=[])
        groups = [dict(offsets=[19], code=0x56, target=8)]
        output, lines, frames = simulate(bytes(rom), p, groups)
        self.assertEqual(lines, 312)
        self.assertEqual(output[19], 0x59)
        self.assertEqual(set(base64.b64decode(frames[0]["src"])), {0x56})
        self.assertEqual(set(base64.b64decode(frames[0]["actual"])), {8})

    def test_local_games(self):
        games = list(Path(".komla-files").glob("*-1983-Amiga.a26"))
        if not games:
            self.skipTest("No local ROMs found")
        for path in games:
            with self.subTest(path=path):
                source, p, groups = load(path)
                output, lines, frames = simulate(source, p, groups)
                self.assertEqual(lines, 262)
                self.assertEqual(len(output), len(source))
                self.assertEqual(output[-6:], source[-6:])
                self.assertTrue(all(not ((a ^ b) & 0xf1) for a, b in zip(source, output)))
                for frame in frames:
                    raw = bytes(v & 14 for v in base64.b64decode(frame["src"]))
                    self.assertNotEqual(raw, base64.b64decode(frame["actual"]))


if __name__ == "__main__":
    unittest.main()
