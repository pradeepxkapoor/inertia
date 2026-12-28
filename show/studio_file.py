"""Blender-side preparation and checks for the portable studio shot."""
import bpy,sys,os
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def export(stage,cars,trio,sound,output):
    stage.frame_start=360
    stage.frame_end=479
    stage.name='Inertia • The last moving part'
    stage.render.resolution_x=1920
    stage.render.resolution_y=810
    stage.render.resolution_percentage=100
    stage.render.fps=24
    stage.render.fps_base=1.
    stage.render.image_settings.file_format='PNG'
    stage.render.image_settings.color_mode='RGB'
    stage.render.image_settings.color_depth='16'
    stage.render.filepath='//studio/'
    stage.render.use_persistent_data=True
    stage.cycles.samples=64
    stage.cycles.use_adaptive_sampling=True
    stage.cycles.adaptive_min_samples=16
    stage.cycles.adaptive_threshold=.015
    stage.cycles.use_denoising=True
    stage.cycles.use_animated_seed=False
    for i,(units,_) in enumerate(cars):
        col=bpy.data.collections.new('01 / Bugatti' if i==0 else '02 / Mercedes')
        stage.collection.children.link(col)
        for orig,copy in units.items():
            stage.collection.objects.unlink(copy)
            if not copy.hide_render:col.objects.link(copy)
    for obj in list(stage.objects):
        if obj.type=='CAMERA' and obj!=stage.camera:stage.collection.objects.unlink(obj)
    for sc in list(bpy.data.scenes):
        if sc!=stage:bpy.data.scenes.remove(sc)
    for tx in list(bpy.data.texts):bpy.data.texts.remove(tx)
    for track in list(bpy.data.sounds):bpy.data.sounds.remove(track)
    for a in bpy.data.actions:
        if a.use_fake_user:a.use_fake_user=False
    bpy.data.orphans_purge(do_recursive=True)
    for i,tag in [(360,'17'),(377,'Rotation'),(385,'Focus pull'),(404,'Two cars'),(456,'Hold')]:
        stage.timeline_markers.new(tag,frame=i)
    stage.frame_set(479)
    editor=stage.sequence_editor_create()
    layer=editor.strips.new_sound('Inertia • pullback',str(sound),channel=1,frame_start=360)
    layer.show_waveform=True
    stage.render.use_sequencer=False
    stage.render.ffmpeg.audio_mixrate=48000
    stage.sync_mode='FRAME_DROP'
    stage.use_audio=True
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.region_3d.view_perspective='CAMERA'
                v.region_3d.view_camera_zoom=8
                v.overlay.show_overlays=False
                v.shading.color_type='MATERIAL'
                v.shading.light='STUDIO'
                v.shading.use_scene_world_render=True
    text=bpy.data.texts.new('Studio.txt')
    text.use_fake_user=True
    text.write('INERTIA  /  THE LAST MOVING PART\n\n'
        'Frames 360 to 479 on this set appear at 47.5 to 52.5 seconds in the studio cut.\n'
        'Scrub backwards from this tableau to the race number stamped on the washer.\n'
        'The cars are held at set poses. The camera, its aperture, the plane of focus\n'
        'and the washer all move on native curves. Sound is packed in the sequencer.\n'
        'The full animations of the two cars are in the other two scene files.\n')
    txt=bpy.data.texts.new('Credits.txt')
    txt.use_fake_user=True
    txt.write((ROOT/'deliverables/Credits.txt').read_text(encoding='utf8'))
    bpy.context.view_layer.update()
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True,relative_remap=True)
def check():
    sc=bpy.context.scene
    assert len(bpy.data.scenes)==1 and not bpy.data.libraries
    assert len(sc.objects)>1200,len(sc.objects)
    assert sc.camera.name.startswith('To the floor')
    assert sc.frame_start==360 and sc.frame_end==479
    assert (sc.render.resolution_x,sc.render.resolution_y)==(1920,810)
    for pic in bpy.data.images:
        if pic.users and pic.source=='FILE' and pic.type=='IMAGE':
            assert pic.packed_file,pic.name
    assert len(bpy.data.sounds)==1
    assert bpy.data.sounds[0].packed_file.size==os.path.getsize(sys.argv[-1])
    s=sc.sequence_editor.strips[0]
    assert s.left_handle==360 and s.right_handle==480
    ring=sc.objects['The last moving part']
    assert ring.animation_data and ring.animation_data.action
    assert sc.render.use_motion_blur
    centers=[]
    for f in range(360,480):
        sc.frame_set(f)
        cam=sc.camera
        assert cam.data.dof.use_dof and cam.data.dof.focus_distance>.02
        assert not ring.hide_render
        centers.append(tuple(cam.matrix_world.translation))
    speed=np.linalg.norm(np.diff(centers,axis=0),axis=1)
    assert np.min(speed)>1e-6
    print('STUDIO CHECK',len(sc.objects),'objects, 120 moving poses, camera steps',speed.min(),speed.max(),flush=True)
if __name__=='__main__':check()
