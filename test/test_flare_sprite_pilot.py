"""Checks for the experimental FLARE composite, not artistic acceptance tests."""
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class FlareSpritePilotTest(unittest.TestCase):
    def test_composite_cells_and_motion(self):
        atlas = Image.open(ROOT / 'assets/sprite-study/flare-pilot/flare-palette-study.png').convert('RGBA')
        self.assertEqual(atlas.size, (2048, 1024))
        for direction in range(8):
            cells = [atlas.crop((i * 128, direction * 128, (i + 1) * 128, (direction + 1) * 128)) for i in range(16)]
            with self.subTest(direction=direction):
                self.assertTrue(all(cell.getbbox() for cell in cells))
                self.assertEqual(len({cell.tobytes() for cell in cells[4:12]}), 8)
                self.assertEqual(len({cell.tobytes() for cell in cells[12:16]}), 4)


if __name__ == '__main__':
    unittest.main()
