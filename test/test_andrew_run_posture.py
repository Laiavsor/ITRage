"""Rig regression for modular Andrew's running posture (requires bpy).

Numerical checks keep the run cycle and standing attack stable; they do not
replace a visual review of motion or of the equipped weapon in every direction.
"""
from pathlib import Path
import math
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from andrew_modular_posture import straighten_running_posture, merged_running_action
script=ROOT/'tools/render_flare_andrew_sword.py'
source=script.read_text();marker='\nfor direction in range(8):'
assert source.count(marker)==1
ns={'__file__':str(script),'__name__':'__posture_test__'}
exec(compile(source.split(marker)[0],str(script),'exec'),ns)
bpy,scene,arm=ns['bpy'],ns['scene'],ns['arm']


def pose(frame):
    scene.frame_set(frame);bpy.context.view_layer.update()
    return {pb.name:pb.matrix.copy() for pb in arm.pose.bones}


def lean(matrices):
    head=matrices['Head'].translation
    hip=matrices['Hip'].translation
    return math.atan2(hip.y-head.y,head.z-hip.z)


def difference(a,b):
    return max(abs(x-y) for ra,rb in zip(a,b) for x,y in zip(ra,rb))


class RunningPostureTest(unittest.TestCase):
    def test_upright_run_preserves_legs_and_other_modes(self):
        frames=tuple(range(1,18))
        original={f:pose(f) for f in frames}
        straighten_running_posture(scene,arm,bpy)
        for frame in range(5,13):
            adjusted=pose(frame)
            with self.subTest(frame=frame):
                # Approximately 12 degrees less pitch, without rotating feet.
                delta=lean(original[frame])-lean(adjusted)
                self.assertGreater(delta,math.radians(10))
                self.assertLess(delta,math.radians(14))
                for bone in ('Hip','Thigh.Left','Shin.Left','Foot.Left','Thigh.Right','Shin.Right','Foot.Right'):
                    self.assertLess(difference(original[frame][bone],adjusted[bone]),1e-5,(frame,bone))
        for frame in (1,2,3,4,13,14,15,16,17):
            adjusted=pose(frame)
            for bone in original[frame]:
                self.assertLess(difference(original[frame][bone],adjusted[bone]),1e-5,(frame,bone))

    def test_running_attack_keeps_run_torso_and_legs_with_attack_arms(self):
        run={'Back':'run torso','Hip':'run hip','Foot.Left':'run foot','Upperarm.Right':'run arm','Hand.Right':'run hand'}
        attack={'Back':'swing torso','Hip':'swing hip','Foot.Left':'swing foot','Upperarm.Right':'swing arm','Hand.Right':'swing hand'}
        merged=merged_running_action(run,attack,{'Hip','Foot.Left'})
        self.assertEqual(merged['Back'],'run torso')
        self.assertEqual(merged['Hip'],'run hip')
        self.assertEqual(merged['Foot.Left'],'run foot')
        self.assertEqual(merged['Upperarm.Right'],'swing arm')
        self.assertEqual(merged['Hand.Right'],'swing hand')

if __name__=='__main__': unittest.main()
