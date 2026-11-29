"""Local checks for the news-image-20261129 entry.

Run from the repository root:  python3 -m pytest tests/ -q
(or: python3 tests/test_render.py)

These checks mirror the grader's gate (PNG, <=1 MiB, <=1024x1024,
deterministic bytes across runs) plus the entry's own readability
requirements (five distinct story bands, non-blank image).
"""
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENTRY = ROOT / "entry.png"
RENDER = ROOT / "render.py"
MAIN = ROOT / "main.py"


def png_size(path):
    """Width/height from a PNG IHDR, stdlib only."""
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert data[12:16] == b"IHDR", "no IHDR"
    w = int.from_bytes(data[16:20], "big")
    h = int.from_bytes(data[20:24], "big")
    return w, h


class TestRender(unittest.TestCase):
    def test_render_script_exists(self):
        self.assertTrue(RENDER.exists(), "render.py missing")

    def test_entry_png_gate_limits(self):
        """Gate: PNG, at most 1 MiB, at most 1024x1024."""
        self.assertTrue(ENTRY.exists(), "entry.png missing - run render.py first")
        size = ENTRY.stat().st_size
        self.assertLessEqual(size, 1_048_576, f"entry.png is {size} bytes, over 1 MiB")
        w, h = png_size(ENTRY)
        self.assertEqual((w, h), (1024, 1024), f"expected 1024x1024, got {w}x{h}")

    def test_render_is_deterministic(self):
        """Two renders must produce byte-identical files (grader runs twice)."""
        subprocess.run([sys.executable, str(RENDER)], cwd=ROOT, check=True,
                       capture_output=True)
        first = ENTRY.read_bytes()
        subprocess.run([sys.executable, str(RENDER)], cwd=ROOT, check=True,
                       capture_output=True)
        second = ENTRY.read_bytes()
        self.assertEqual(hashlib.sha256(first).hexdigest(),
                         hashlib.sha256(second).hexdigest(),
                         "render is not deterministic")

    def test_image_is_not_blank_and_has_five_bands(self):
        """Bands must be visually distinct; the image must not be blank."""
        from PIL import Image
        img = Image.open(ENTRY).convert("RGB")
        px = img.load()
        # sample the middle of each story band (y centres from the layout)
        band_ys = [226, 486, 684, 820, 956]
        means = []
        for y in band_ys:
            rs = gs = bs = n = 0
            for x in range(60, 964, 8):
                r, g, b = px[x, y]
                rs += r; gs += g; bs += b; n += 1
            means.append((rs // n, gs // n, bs // n))
        # all five band means must differ from each other
        self.assertEqual(len(set(means)), 5, f"bands not distinct: {means}")
        # overall pixel spread must be large (not a flat image)
        import statistics
        vals = [px[x, y][0] for x in range(0, 1024, 16) for y in range(0, 1024, 16)]
        self.assertGreater(statistics.pstdev(vals), 20, "image looks blank/flat")

    def test_main_py_is_stdlib_only_and_copies(self):
        """main.py must run with -P -s, stdlib only, and reproduce entry.png."""
        self.assertTrue(MAIN.exists(), "main.py missing")
        src = MAIN.read_text()
        for banned in ("PIL", "pillow", "numpy", "requests"):
            self.assertNotIn(banned, src, f"main.py must be stdlib-only, found {banned}")
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
            for _ in range(2):
                subprocess.run([sys.executable, "-P", "-s", str(MAIN)],
                               cwd=ROOT, check=True, capture_output=True, env=env)
            out = Path(tmp) / "entry.png"
            self.assertTrue(out.exists(), "main.py did not write entry.png")
            self.assertEqual(out.read_bytes(), ENTRY.read_bytes(),
                             "main.py output differs from committed entry.png")


if __name__ == "__main__":
    unittest.main(verbosity=2)
