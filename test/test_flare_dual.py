"""Data integrity tests for the dual-pistol experiment, not art approval."""
import unittest
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]

class DualSpritesTest(unittest.TestCase):
    def test_cells_and_distinct_weapon_pose(self):
        with Image.open(ROOT / 'assets/sprite-study/flare-dual/andrew-dual-pistols.png') as im:
            dual = im.convert('RGBA')
        with Image.open(ROOT / 'assets/sprite-study/flare-redraw-v2/andrew-flare-redraw-study.png') as im:
            mace = im.convert('RGBA')
        self.assertEqual(dual.size, (3072,1536))
        for row in range(8):
            frames=[dual.crop((f*192,row*192,(f+1)*192,(row+1)*192)) for f in range(16)]
            with self.subTest(row=row):
                for cell in frames:
                    bbox=cell.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox()
                    self.assertIsNotNone(bbox)
                    self.assertTrue(bbox[0]>0 and bbox[1]>0 and bbox[2]<192 and bbox[3]<192,bbox)
                self.assertEqual(len({f.tobytes() for f in frames[4:12]}),8)
                # 12/14 deliberately repeat neutral pose; 13 and 15 recoil different hands.
                self.assertEqual(len({f.tobytes() for f in frames[12:16]}),3)
                old=mace.crop((0,row*192,192,(row+1)*192))
                self.assertIsNotNone(ImageChops.difference(old.convert('RGB'),frames[0].convert('RGB')).getbbox())

if __name__ == '__main__':
    unittest.main()
