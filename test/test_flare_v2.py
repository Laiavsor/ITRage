"""Structural tests for the second FLARE-derived animation study."""
import unittest
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/sprite-study/flare-redraw-v2'


class AndrewV2Test(unittest.TestCase):
    def test_all_frames_fit_and_motion_varies(self):
        with Image.open(OUT / 'andrew-flare-redraw-study.png') as im:
            atlas = im.convert('RGBA')
        self.assertEqual(atlas.size, (3072, 1536))
        for direction in range(8):
            cells = [atlas.crop((f*192, direction*192, (f+1)*192, (direction+1)*192)) for f in range(16)]
            with self.subTest(direction=direction):
                for cell in cells:
                    bbox = cell.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
                    self.assertIsNotNone(bbox)
                    self.assertTrue(bbox[0] > 0 and bbox[1] > 0 and bbox[2] < 192 and bbox[3] < 192, bbox)
                self.assertEqual(len({f.tobytes() for f in cells[4:12]}), 8)
                self.assertEqual(len({f.tobytes() for f in cells[12:16]}), 4)

    def test_new_stance_differs_from_previous(self):
        old = ROOT / 'assets/sprite-study/flare-redraw/andrew-flare-redraw-study.png'
        with Image.open(old) as im:
            v1 = im.convert('RGBA').crop((0, 2 * 192, 192, 3 * 192))
        with Image.open(OUT / 'andrew-flare-redraw-study.png') as im:
            v2 = im.convert('RGBA').crop((0, 2 * 192, 192, 3 * 192))
        # Compare RGB and alpha; this checks change, not that the pose is correct.
        self.assertIsNotNone(ImageChops.difference(v1.convert('RGB'), v2.convert('RGB')).getbbox())

    def test_preview_files(self):
        with Image.open(OUT / 'andrew-flare-scene-test.gif') as gif:
            self.assertGreater(gif.n_frames, 16)
        with Image.open(OUT / 'scene-background.png') as image:
            self.assertEqual(image.size, (800, 600))
        with Image.open(OUT / 'andrew-scene-still.png') as image:
            self.assertEqual(image.size, (800, 600))


if __name__ == '__main__':
    unittest.main()
