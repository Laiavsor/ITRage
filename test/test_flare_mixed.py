"""Integrity checks only, not artistic or gameplay approval."""
import unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

class MixedSpritesTest(unittest.TestCase):
    def test_atlas_cells(self):
        with Image.open(ROOT / 'assets/sprite-study/flare-mixed/andrew-mace-offhand-pistol.png') as image:
            atlas = image.convert('RGBA')
        self.assertEqual(atlas.size, (3840, 1536))
        for row in range(8):
            cells = [atlas.crop((f*192,row*192,(f+1)*192,(row+1)*192)) for f in range(20)]
            with self.subTest(row=row):
                for cell in cells:
                    b = cell.getchannel('A').point(lambda a: 255 if a>8 else 0).getbbox()
                    self.assertIsNotNone(b)
                    self.assertTrue(b[0]>0 and b[1]>0 and b[2]<192 and b[3]<192, b)
                self.assertEqual(len({c.tobytes() for c in cells[4:12]}),8)
                self.assertEqual(len({c.tobytes() for c in cells[12:16]}),4)
                self.assertEqual(len({c.tobytes() for c in cells[16:20]}),3)

if __name__ == '__main__':
    unittest.main()
