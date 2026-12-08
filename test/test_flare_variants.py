"""Integrity checks for experimental sword/shield and rapier sheets."""
import unittest
from pathlib import Path
from PIL import Image, ImageChops
ROOT=Path(__file__).resolve().parents[1]

class VariantsTest(unittest.TestCase):
    def test_distinct_variants_and_full_atlases(self):
        path=ROOT/'assets/sprite-study/flare-sword'
        with Image.open(path/'andrew-onehand-sword.png') as image:
            sword=image.convert('RGBA')
        for name in ('andrew-onehand-rapier.png','andrew-sword-shield.png'):
            with Image.open(path/name) as image:
                atlas=image.convert('RGBA')
            self.assertEqual(atlas.size,(3072,1536))
            for row in range(8):
                cells=[atlas.crop((f*192,row*192,(f+1)*192,(row+1)*192)) for f in range(16)]
                for cell in cells:
                    b=cell.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox()
                    self.assertIsNotNone(b)
                    self.assertTrue(b[0]>0 and b[1]>0 and b[2]<192 and b[3]<192,(name,row,b))
                self.assertEqual(len({c.tobytes() for c in cells[4:12]}),8,(name,row))
                distinct=len({c.tobytes() for c in cells[12:16]})
                if name=='andrew-onehand-rapier.png':
                    # Return intentionally repeats the windup pose; stochastic
                    # render noise may still make their pixels differ.
                    self.assertGreaterEqual(distinct,3,(name,row))
                else:
                    self.assertEqual(distinct,4,(name,row))
                old=sword.crop((13*192,row*192,14*192,(row+1)*192))
                self.assertIsNotNone(ImageChops.difference(old.convert('RGB'),cells[13].convert('RGB')).getbbox())

if __name__=='__main__': unittest.main()
