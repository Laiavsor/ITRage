"""Rig-space thrust regression. Requires Blender 4.2 bpy and source models.

This verifies the point's trajectory, not the artistic quality of the pose.
Run from the repository root with the same bpy environment as the renderer.
"""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
script=ROOT/'tools/render_flare_andrew_rapier.py'
source=script.read_text()
marker='\nfor direction in range(8):'
assert source.count(marker)==1
ns={'__file__':str(script),'__name__':'__pose_test__'}
exec(compile(source.split(marker)[0],str(script),'exec'),ns)
bpy,scene,arm=ns['bpy'],ns['scene'],ns['arm']

class RapierPoseTest(unittest.TestCase):
    def test_tip_advances_forward_instead_of_sweeping_sideways(self):
        tips=[]
        for frame in (13,14,15,16):
            scene.frame_set(frame);bpy.context.view_layer.update()
            ob=bpy.data.objects['Rapier blade'].evaluated_get(bpy.context.evaluated_depsgraph_get())
            mesh=ob.to_mesh()
            tip=ob.matrix_world @ mesh.vertices[8].co
            hand=arm.matrix_world @ arm.pose.bones['Hand.Right'].head
            tips.append(tip.copy())
            # The tip is in front of the hand in rig coordinates.
            self.assertLess(tip.y-hand.y,-.55)
            self.assertLess(abs(tip.x-hand.x),.10)
            ob.to_mesh_clear()
        # Thrust extends along -Y then returns; avoid substantial side sweep.
        self.assertLess(tips[1].y,tips[0].y-.08)
        self.assertLess(tips[2].y,tips[1].y-.08)
        self.assertGreater(tips[3].y,tips[2].y+.15)
        self.assertLess(max(t.x for t in tips)-min(t.x for t in tips),.04)
        self.assertLess(max(t.z for t in tips)-min(t.z for t in tips),.04)

if __name__=='__main__': unittest.main()
