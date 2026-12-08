"""Validate shared body/socket assets; visual occlusion still needs review."""
import json
import unittest
from pathlib import Path
from PIL import Image, ImageChops

ROOT=Path(__file__).resolve().parents[1]/'assets/sprite-study/andrew-modular'
class ModularAssetsTest(unittest.TestCase):
    def test_shared_sheets_and_socket_coverage(self):
        data=json.loads((ROOT/'sockets.json').read_text())
        self.assertEqual(data['cell'],192);self.assertEqual(data['anchor'],[96,159]);self.assertEqual(data['depthScale'],4096)
        for mode,frames,rows in [('base',16,8),('run',32,16)]:
            with Image.open(ROOT/f'andrew-{mode}-body.png') as image: body=image.convert('RGBA')
            with Image.open(ROOT/f'andrew-{mode}-depth.png') as image: depth=image.convert('RGBA')
            self.assertEqual(body.size,(3072,rows*192));self.assertEqual(depth.size,body.size)
            self.assertEqual(len(data[mode]),8)
            for direction in range(8):
                self.assertEqual(len(data[mode][direction]),frames)
                for frame in range(frames):
                    col=frame if mode=='base' else frame%16
                    row=direction if mode=='base' else direction*2+frame//16
                    region=(col*192,row*192,(col+1)*192,(row+1)*192)
                    alpha=body.crop(region).getchannel('A')
                    self.assertIsNotNone(alpha.getbbox(),(mode,direction,frame))
                    socket=data[mode][direction][frame]
                    for key in ('origin','tip','left','right'):
                        self.assertEqual(len(socket[key]),3)
                        self.assertTrue(all(isinstance(n,(int,float)) for n in socket[key]))
                        self.assertTrue(0<socket[key][2]<15.99)
                    encoded=depth.crop(region)
                    self.assertIsNotNone(encoded.getchannel('R').getbbox(),(mode,direction,frame))

    def test_two_independent_weapon_images(self):
        catalog=json.loads((ROOT/'items.json').read_text())
        self.assertEqual(catalog['category'],'one-handed-slashing')
        self.assertEqual([item['id'] for item in catalog['items']],['steel','tech'])
        self.assertEqual([item['sprite'] for item in catalog['items']],['sword-steel.png','sword-tech.png'])
        with Image.open(ROOT/'sword-steel.png') as image: steel=image.convert('RGBA')
        with Image.open(ROOT/'sword-tech.png') as image: tech=image.convert('RGBA')
        self.assertEqual(steel.size,(128,256));self.assertEqual(tech.size,steel.size)
        self.assertIsNotNone(ImageChops.difference(steel.convert('RGB'),tech.convert('RGB')).getbbox())
        self.assertLess(steel.getchannel('A').getbbox()[2]-steel.getchannel('A').getbbox()[0],64)

if __name__=='__main__': unittest.main()
