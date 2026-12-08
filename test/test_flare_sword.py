"""Sprite integrity checks, not artistic approval."""
import unittest
from pathlib import Path
from PIL import Image, ImageChops
ROOT=Path(__file__).resolve().parents[1]

class SwordTest(unittest.TestCase):
    def test_sword_and_animation_cells(self):
        with Image.open(ROOT/'assets/sprite-study/flare-sword/andrew-onehand-sword.png') as im:
            atlas=im.convert('RGBA')
        with Image.open(ROOT/'assets/sprite-study/flare-redraw-v2/andrew-flare-redraw-study.png') as im:
            mace=im.convert('RGBA')
        self.assertEqual(atlas.size,(3072,1536))
        for row in range(8):
            cells=[atlas.crop((f*192,row*192,(f+1)*192,(row+1)*192)) for f in range(16)]
            for cell in cells:
                b=cell.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox()
                self.assertIsNotNone(b)
                self.assertTrue(b[0]>0 and b[1]>0 and b[2]<192 and b[3]<192,b)
            self.assertEqual(len({c.tobytes() for c in cells[4:12]}),8)
            self.assertEqual(len({c.tobytes() for c in cells[12:16]}),4)
            old=mace.crop((13*192,row*192,14*192,(row+1)*192))
            self.assertIsNotNone(ImageChops.difference(old.convert('RGB'),cells[13].convert('RGB')).getbbox())

if __name__=='__main__': unittest.main()
