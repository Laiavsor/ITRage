"""Sprite integrity, not an assessment of artistic quality or gait realism."""
from pathlib import Path
import unittest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

class RunningAttackTest(unittest.TestCase):
    def test_all_actions_and_run_phases(self):
        for profile, actions in {'mace':['main'], 'pistols':['main'], 'mixed':['main','offhand'], 'sword':['main'], 'rapier':['main'], 'swordshield':['main']}.items():
            for action in actions:
                path=ROOT/'assets/sprite-study/flare-runattack'/f'andrew-{profile}-{action}-run.png'
                with Image.open(path) as image:
                    atlas=image.convert('RGBA')
                self.assertEqual(atlas.size,(3072,3072))
                for direction in range(8):
                    for upper in range(4):
                        cells=[]
                        for stride in range(8):
                            x=(upper%2)*8+stride; y=direction*2+upper//2
                            c=atlas.crop((x*192,y*192,(x+1)*192,(y+1)*192))
                            bounds=c.getchannel('A').point(lambda a:255 if a>8 else 0).getbbox()
                            self.assertIsNotNone(bounds,(profile,action,direction,upper,stride))
                            self.assertTrue(bounds[0]>0 and bounds[1]>0 and bounds[2]<192 and bounds[3]<192, bounds)
                            cells.append(c.tobytes())
                        self.assertEqual(len(set(cells)),8,(profile,action,direction,upper))

if __name__ == '__main__':
    unittest.main()
