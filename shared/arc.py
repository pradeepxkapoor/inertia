"""Freeze a performance and move the optical centre around it.

The camera's focus plane provides the initial centre of rotation unless an
explicit distance is supplied. Render every view separately in Cycles.
"""
import os, sys, bpy
from math import radians
from mathutils import Matrix, Vector
from pathlib import Path

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from runshot import render

env=os.environ
sc=bpy.context.scene
held=int(env['FAVORITE'])
count=int(env['VIEWS'])
arc=radians(float(env['ARC']))
pitch=radians(float(env['PITCH']))
pull=float(env['PULL'])
sc.frame_set(held)
bpy.context.view_layer.update()
source=sc.camera
cam=source.copy()
cam.data=source.data.copy()
cam.name='Inspection camera'
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.parent=None
cam.constraints.clear()
sc.collection.objects.link(cam)
sc.camera=cam
sc.render.use_motion_blur=False
frame=source.matrix_world.copy()
R=frame.to_quaternion().to_matrix().to_4x4()
z=R.to_3x3()@Vector((0,0,1))
D=float(env.get('PIVOT','0')) or cam.data.dof.focus_distance
centre=frame.translation-z*D
dist=(1+pull)*D
cam.data.dof.focus_object=None
cam.data.dof.focus_distance=dist
cam.data.dof.aperture_fstop=max(11,cam.data.dof.aperture_fstop)
print('Arc view',held,'centre',centre,'distance',D,'count',count,flush=True)
def update(i):
    # Hold all actor transforms fixed to allow reuse of geometry on-device.
    t=i*2/(count-1)-1
    rotation=Matrix.Rotation(t*arc,4,'Z')@R@Matrix.Rotation(-t*pitch,4,'X')
    cam.matrix_world=Matrix.Translation(centre)@rotation@Matrix.Translation((0,0,dist))
render(update,count,Path(bpy.data.filepath).parent,hold_time=True)
