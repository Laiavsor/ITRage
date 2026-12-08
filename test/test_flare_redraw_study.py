"""Structural checks on the exploratory FLARE derivative, not art approval."""
import unittest
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/sprite-study/flare-redraw'
CELL = 192


class RedrawStudyTest(unittest.TestCase):
    def test_frames_and_safe_bounds(self):
        atlas = Image.open(OUT / 'andrew-flare-redraw-study.png').convert('RGBA')
        self.assertEqual(atlas.size, (16 * CELL, 8 * CELL))
        for direction in range(8):
            frames = [atlas.crop((f*CELL, direction*CELL, (f+1)*CELL, (direction+1)*CELL)) for f in range(16)]
            with self.subTest(direction=direction):
                for frame in frames:
                    bbox = frame.getchannel('A').point(lambda p: 255 if p > 8 else 0).getbbox()
                    self.assertIsNotNone(bbox)
                    self.assertTrue(bbox[0] > 0 and bbox[1] > 0 and bbox[2] < CELL and bbox[3] < CELL, bbox)
                self.assertEqual(len({frame.tobytes() for frame in frames[4:12]}), 8)
                self.assertEqual(len({frame.tobytes() for frame in frames[12:16]}), 4)

    def test_scene_gif_changes_character_not_background(self):
        with Image.open(OUT / 'andrew-flare-scene-test.gif') as gif:
            self.assertGreater(gif.n_frames, 16)
            gif.seek(0)
            first = gif.convert('RGB')
            gif.seek(19)
            later = gif.convert('RGB')
        self.assertIsNone(ImageChops.difference(first.crop((0, 400, 200, 600)), later.crop((0, 400, 200, 600))).getbbox())
        self.assertIsNotNone(ImageChops.difference(first, later).getbbox())


if __name__ == '__main__':
    unittest.main()
