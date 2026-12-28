"""Test the delivered Blender file in a clean process. No driver registration."""
from pathlib import Path
import sys, json, math, bpy
import numpy as np
out=Path(sys.argv[sys.argv.index('--')+1])
sc=bpy.context.scene
saved=sc.frame_current
base=Path(bpy.data.filepath)
name=base.stem
cuts={int(m.frame):m.name for m in sc.timeline_markers}
total=sc.frame_end-sc.frame_start+1

def inspect_images():
    pics={}
    missing=[]
    for p in bpy.data.images:
        if not p.users or p.type in {'RENDER_RESULT','COMPOSITING'}:continue
        w,h=tuple(p.size)
        pics[p.name]=dict(dimensions=[w,h],packed=len(p.packed_files),usage=p.users)
        if not w or not h or not p.packed_files:missing.append(p.name)
    print('Images:',len(pics),'Missing or unpacked',missing,flush=True)
    assert not missing,(missing,pics)
    assert all(f.name=='Bfont' or not f.users or f.packed_file for f in bpy.data.fonts)
    assert not bpy.data.libraries
    return pics

def inspect_animation():
    assert sc.camera is not None
    cam=sc.camera
    keycount=0
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for group in strip.channelbags:
                    for curve in group.fcurves:
                        keycount+=len(curve.keyframe_points)
    assert keycount>10
    print('Animation keys',keycount,len(bpy.data.actions),'actions /',total,'frames',flush=True)
    last=None
    changes=[]
    final=[]
    pos={o.name:None for o in sc.objects}
    dynamic=set();visible=set()
    for i in range(sc.frame_start,sc.frame_end+1):
        sc.frame_set(i)
        c=cam.data
        p=cam.matrix_world.to_translation()
        q=cam.matrix_world.to_quaternion()
        assert c.lens>0 and (not c.dof.use_dof or c.dof.focus_distance>0)
        assert all(math.isfinite(v) for v in (*p,*q,c.lens,c.dof.focus_distance))
        if last:
            dist=(p-last[0]).length
            angle=math.degrees(q.rotation_difference(last[1]).angle)
            angle=min(angle,360.-angle)
            mm=abs(last[2]-c.lens)
            if i not in cuts and (angle>6 or dist>1.5 or mm>6):
                changes.append(dict(frame=i,rotation=round(angle,3),travel=round(dist,4),lens=round(mm,2)))
        last=(p,q,c.lens)
        if i in cuts or i in (saved,sc.frame_start,sc.frame_end):
            final.append(dict(frame=i,shot=cuts.get(i,''),origin=[round(x,5) for x in p],lens=round(c.lens,3),
                              focus=round(c.dof.focus_distance,4),fstop=round(c.dof.aperture_fstop,2),exposure=sc.view_settings.exposure))
        if (i-sc.frame_start)%12==0 or i in (saved,sc.frame_end):
            for o in sc.objects:
                if o.type not in ('MESH','CURVE','FONT','SURFACE'):continue
                matrix=tuple(x for row in o.matrix_world for x in row)
                assert all(math.isfinite(x) for x in matrix)
                if not o.hide_render:visible.add(o.name)
                if pos[o.name] is not None and matrix!=pos[o.name]:dynamic.add(o.name)
                pos[o.name]=matrix
    sc.frame_set(saved)
    print('Camera jumps for review',len(changes),changes[:4],flush=True)
    return dict(keys=keycount,actions=len(bpy.data.actions),moving_geometry=len(dynamic),visible_geometry=len(visible),
                camera=final,review=changes)

def main():
    assert sc.render.fps==24 and sc.render.fps_base==1
    assert sc.render.resolution_x*27==sc.render.resolution_y*64
    assert sc.frame_start<=sc.frame_current<=sc.frame_end
    print('Checking',base.name,'frames',sc.frame_start,sc.frame_end,'saved at',saved)
    assets=inspect_images()
    sounds={s.name:s.packed_file.size for s in bpy.data.sounds if s.users}
    if sounds:
        assert len(sounds)==1 and min(sounds.values())>0 and not sc.render.use_sequencer
        strip=sc.sequence_editor.strips['INERTIA • stereo']
        assert strip.left_handle==0 and strip.right_handle==576
        print('Packed soundtrack',sounds,flush=True)
    action=inspect_animation()
    meshes={o.data for o in sc.objects if o.type=='MESH'}
    tr=sum(len(m.loop_triangles) for m in meshes)
    vertices=sum(len(m.vertices) for m in meshes)
    print('Selected',name,len(meshes),'meshes,',vertices,'vertices,',tr,'triangles',flush=True)
    report=dict(scene=name,blender=bpy.app.version_string,frames=total,start=sc.frame_start,end=sc.frame_end,favorite=saved,
                fiducials=cuts,objects=len(sc.objects),materials=len(bpy.data.materials),meshes=len(meshes),
                triangles=tr,vertices=vertices,images=assets,sounds=sounds,**action)
    out.mkdir(parents=True,exist_ok=True)
    (out/(name+'.json')).write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
main()
