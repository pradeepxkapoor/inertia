"""Render any frame range in the two packed .blend masters with runshot."""
from pathlib import Path
import sys, os, json, bpy
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from runshot import render
scene=bpy.context.scene
if os.getenv('FREEZE')=='1':
    scene.render.use_motion_blur=False
if os.getenv('SHUTTER'):
    scene.render.motion_blur_shutter=float(os.getenv('SHUTTER'))
if 'USE_DOF' in os.environ:
    scene.camera.data.dof.use_dof=os.getenv('USE_DOF')=='1'
if os.getenv('EXPOSURE'):
    scene.view_settings.exposure=float(os.getenv('EXPOSURE'))
if os.getenv('PRINT_CAMERA'):
    scene.camera=scene.objects[os.environ['PRINT_CAMERA']]
    assert scene.camera.type=='CAMERA'
source=scene.camera
favorite=int(os.getenv('FAVORITE','-1'))
stops=json.loads(os.getenv('PRINT_STOPS','{}'))
def frame(f):
    if 'STILL_LENS' not in os.environ:return
    if f!=favorite and str(f) not in stops:
        scene.camera=source
        return
    # Widen the field for a large print and hold more of the fasteners
    # in focus. Leave the original animated film camera alone.
    camera=source.copy()
    camera.data=source.data.copy()
    camera.animation_data_clear()
    camera.data.animation_data_clear()
    camera.name='Print camera'
    if f==favorite:
        camera.data.lens*=float(os.environ['STILL_LENS'])
        camera.data.shift_y+=float(os.environ['STILL_SHIFT'])
    camera.data.dof.aperture_fstop=stops.get(str(f),11.)
    scene.collection.objects.link(camera)
    scene.camera=camera
render(frame,scene.frame_end+1,Path(bpy.data.filepath).resolve().parent)
