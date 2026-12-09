"""Validate shared body/socket assets; visual occlusion still needs review."""
import json
import unittest
from pathlib import Path
from PIL import Image, ImageChops

ASSETS=Path(__file__).resolve().parents[1]/'assets/sprite-study'
ROOT=ASSETS/'andrew-modular'
class ModularAssetsTest(unittest.TestCase):
    def test_shared_sheets_and_socket_coverage(self):
        one = ('blunt', 'piercing', 'casting', 'ranged', 'slashing')
        mix_folders = tuple(
            f'andrew-modular-mix-{m}-{o}'
            for m in one for o in one
            if m != o and not (m == 'blunt' and o == 'ranged')
        )
        two_folders = tuple(
            f'andrew-modular-{p}'
            for p in ('twopiercing', 'twoslashing', 'twoblunt', 'tworangedlight', 'tworangedheavy', 'twocasting')
        )
        folders = (
            'andrew-modular', 'andrew-modular-piercing', 'andrew-modular-swordshield',
            'andrew-modular-blunt', 'andrew-modular-ranged', 'andrew-modular-casting',
            'andrew-modular-bluntshield', 'andrew-modular-piercingshield',
            'andrew-modular-rangedshield', 'andrew-modular-castingshield',
            'andrew-modular-pairranged', 'andrew-modular-pairblunt',
            'andrew-modular-pairpiercing', 'andrew-modular-paircasting',
            'andrew-modular-pairslashing', 'andrew-modular-mixed',
        ) + mix_folders + two_folders
        self.assertEqual(len(folders), 41)
        for folder in folders:
            with self.subTest(folder=folder): self.validate_profile(ASSETS/folder)

    def validate_profile(self,root):
        data=json.loads((root/'sockets.json').read_text())
        self.assertEqual(data['cell'],192);self.assertEqual(data['anchor'],[96,159]);self.assertEqual(data['depthScale'],4096)
        is_mixed = root.name.endswith('-mixed') or root.name.startswith('andrew-modular-mix-')
        modes=[('base',20,8),('run',32,16),('offrun',32,16)] if is_mixed else [('base',16,8),('run',32,16)]
        for mode,frames,rows in modes:
            with Image.open(root/f'andrew-{mode}-body.png') as image: body=image.convert('RGBA')
            with Image.open(root/f'andrew-{mode}-depth.png') as image: depth=image.convert('RGBA')
            self.assertEqual(body.size,((20 if mode=='base' and frames==20 else 16)*192,rows*192));self.assertEqual(depth.size,body.size)
            self.assertEqual(len(data[mode]),8)
            for direction in range(8):
                self.assertEqual(len(data[mode][direction]),frames)
                for frame in range(frames):
                    col=frame if mode=='base' else frame%16
                    row=direction if mode=='base' else direction*2+frame//16
                    region=(col*192,row*192,(col+1)*192,(row+1)*192)
                    alpha=body.crop(region).getchannel('A')
                    bounds=alpha.point(lambda a:255 if a>8 else 0).getbbox()
                    self.assertIsNotNone(bounds,(mode,direction,frame))
                    self.assertTrue(bounds[0]>0 and bounds[1]>0 and bounds[2]<192 and bounds[3]<192,(mode,direction,frame,bounds))
                    socket=data[mode][direction][frame]
                    for key in ('origin','tip','left','right'):
                        self.assertEqual(len(socket[key]),3)
                        self.assertTrue(all(isinstance(n,(int,float)) for n in socket[key]))
                        self.assertTrue(0<socket[key][2]<15.99)
                    if 'offhand' in data:
                        for point in ('origin','tip','left','right'):
                            xyz=data['offhand'][mode][direction][frame][point]
                            self.assertEqual(len(xyz),3)
                            self.assertTrue(all(isinstance(n,(int,float)) for n in xyz))
                            self.assertTrue(0<xyz[2]<15.99)
                    encoded=depth.crop(region)
                    self.assertIsNotNone(encoded.getchannel('R').getbbox(),(mode,direction,frame))

    def test_piercing_catalog(self):
        root=ASSETS/'andrew-modular-piercing'
        catalog=json.loads((root/'items.json').read_text())
        self.assertEqual(catalog['category'],'one-handed-piercing')
        self.assertEqual([i['id'] for i in catalog['items']],['silver','tech'])
        for item in catalog['items']:
            with Image.open(root/item['sprite']) as img: self.assertEqual(img.size,(128,256))

    def test_shield_catalog(self):
        root=ASSETS/'andrew-modular-swordshield'
        catalog=json.loads((root/'shields.json').read_text())
        self.assertEqual(catalog['category'],'shield')
        self.assertEqual([i['id'] for i in catalog['items']],['bronze','tech'])
        for item in catalog['items']:
            with Image.open(root/item['sprite']) as img: self.assertEqual(img.size,(128,192))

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

    def test_twohand_catalogs(self):
        specs = [
            ('andrew-modular-twopiercing', 'two-handed-piercing', ['plain', 'tech']),
            ('andrew-modular-twoslashing', 'two-handed-slashing', ['plain', 'tech']),
            ('andrew-modular-twoblunt', 'two-handed-blunt', ['plain', 'tech']),
            ('andrew-modular-tworangedlight', 'two-handed-ranged-light', ['plain', 'tech']),
            ('andrew-modular-tworangedheavy', 'two-handed-ranged-heavy', ['plain', 'tech']),
            ('andrew-modular-twocasting', 'two-handed-casting', ['plain', 'tech']),
        ]
        for folder, category, ids in specs:
            root = ASSETS / folder
            catalog = json.loads((root / 'items.json').read_text())
            self.assertEqual(catalog['category'], category)
            self.assertEqual([i['id'] for i in catalog['items']], ids)
            for item in catalog['items']:
                with Image.open(root / item['sprite']) as img:
                    self.assertEqual(img.size, (128, 256))

if __name__=='__main__': unittest.main()
