"""The crossing. Open-air, long-lens miniature lenses and a moving chase."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
import motors,earth,lenses
from runshot import render
from negative import pack_stills
def configure():
    sc.render.engine='CYCLES'
    sc.render.resolution_x=1920
    sc.render.resolution_y=810
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='16'
    sc.render.use_persistent_data=True
    sc.render.fps=24
    sc.render.fps_base=1.
    sc.cycles.max_bounces=6
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=4
    sc.cycles.transparent_max_bounces=9
    sc.cycles.transmission_bounces=5
    sc.cycles.sample_clamp_indirect=5.55
    sc.cycles.use_denoising=True
    sc.cycles.samples=80
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_min_samples=16
    sc.cycles.adaptive_threshold=.013
def setup():
    configure()
    blue,red=motors.cars()
    earth.stage()
    from pickup import add_spray
    add_spray(blue,red)
    from current import free
    free()
    lenses.camera()
    sc.frame_start=0
    sc.frame_end=1355
    sc.frame_set(1092)
    bpy.context.view_layer.update()
def packed():
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                s=area.spaces.active
                s.region_3d.view_perspective='CAMERA'
                s.region_3d.view_camera_zoom=10
                s.overlay.show_overlays=False
                s.shading.color_type='MATERIAL'
                s.shading.light='STUDIO'
                s.shading.use_scene_world_render=True
    if SCORE.exists():
        ed=sc.sequence_editor_create()
        track=ed.strips.new_sound('INERTIA   /   Chases',str(SCORE),channel=1,frame_start=0)
        sc.render.use_sequencer=False
        sc.render.ffmpeg.audio_mixrate=48000
        sc.use_audio=True;sc.sync_mode='FRAME_DROP'
    for file in [HERE/'Notes.md',ROOT/'deliverables/Credits.txt']:
        if file.exists():
            tx=bpy.data.texts.new(file.name);tx.use_fake_user=True
            tx.write(file.read_text(encoding='utf8'))
    pack_stills()
    sc.render.filepath='//chase/'
    bpy.context.preferences.filepaths.save_version=0
    dest=Path(os.environ['OUT_BLEND'])
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_suffix('.building.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=True)
    os.replace(tmp,dest)
    tick('Complete',dest,round(dest.stat().st_size*1.e-6,1),'MB')
setup()
if os.environ.get('OUT_BLEND'):packed()
else:render(lambda f:None,1356,HERE)
