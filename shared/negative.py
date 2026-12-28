"""Bake rigid action for ordinary Blender playback, without scripted drivers.

The master negative is a self-contained animated project. The scene generator
is the source of all poses. Save samples on the film frames and, for the fast
portion, at the opening and closing of the short virtual shutter.
"""
from pathlib import Path
import os, time, bpy, mathutils, json
import numpy as np

LINEAR=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
CONSTANT=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['CONSTANT'].value

def store_action(item, field, data, times, discrete=False):
    """Make one dense F-curve per varying component. Discard static tails."""
    used=0
    if data.ndim==1:
        data=data[:,None]
    for index,values in enumerate(data.T):
        # Keep the last frame before and first after a moving interval.
        change=np.flatnonzero(np.diff(values)!=0)
        if not len(change):continue
        keep=np.union1d(change,change+1)
        anim=item.animation_data_create()
        action=anim.action
        if not action:
            action=bpy.data.actions.new(item.name+' • Motion')
            anim.action=action
        fc=action.fcurve_ensure_for_datablock(item,field,index=index)
        fc.keyframe_points.add(len(keep))
        coords=np.column_stack((times[keep],values[keep])).astype('f').ravel()
        fc.keyframe_points.foreach_set('co',coords)
        fc.keyframe_points.foreach_set('interpolation',np.full(len(keep),CONSTANT if discrete else LINEAR,dtype='i'))
        fc.update()
        used+=len(keep)
    return used

def pack_stills():
    for pic in bpy.data.images:
        # Blender labels freshly generated textures UV_TEST even after
        # populating every pixel with a custom mask. Commit their pixels now.
        if pic.source=='GENERATED' and pic.has_data and not pic.packed_file and pic.type in {'IMAGE','UV_TEST'}:
            pic.pack()
            assert pic.packed_file,pic.name
    bpy.ops.file.pack_all()

def cache(update,total,base,out,sc):
    env=os.environ
    start_wall=time.perf_counter()
    first=int(env.get('BAKE_START',0))
    last=int(env.get('BAKE_END',total-1))
    flash=float(env.get('SHUTTER','.27'))
    high=int(env.get('SUBFRAMES',-1))
    markers=json.loads(env.get('MARKERS','{}'))
    cuts=set(int(f) for f in markers.values())
    times=[]
    for i in range(first,last+1):
        if (i<=high or i in cuts or i+1 in cuts) and flash>0:
            # Keep the shutter well inside the cut even when the integers on
            # either side are from incompatible views. Add a rounding guard.
            span=flash*.501
            times.extend((i-span,i,i+span))
        else:
            times.append(i)
    times=np.array(times,'f')
    update(first)
    obs=list(sc.objects)
    print(f'Baking {len(obs)} objects for {len(times)} positions',flush=True)
    # Use the stored rotation mode when sampling. Transform to continuous
    # quaternions after capture to avoid Euler ambiguity and flipped signs.
    xyz=np.empty((len(times),len(obs),12),np.float32)
    def channels():
        fields=[(sc,'view_settings.exposure',False),(sc.render.id_data,'render.motion_blur_shutter',False)]
        for c in bpy.data.cameras:
            fields.extend((c,name,name=='dof.use_dof') for name in ('lens','dof.focus_distance','dof.aperture_fstop','dof.use_dof','shift_x','shift_y','clip_start','clip_end'))
        for l in bpy.data.lights:
            fields.extend((l,name,False) for name in ('energy','color'))
        # Record explicitly animated shader inputs without binding external scripts.
        for tree in [m.node_tree for m in list(bpy.data.materials)+list(bpy.data.worlds) if m.node_tree]:
            for node in tree.nodes:
                for socket in (*node.inputs,*node.outputs):
                    if not hasattr(socket,'default_value') or (socket.is_output and node.type not in ('VALUE','RGB')):continue
                    if socket.type not in ('RGBA','VECTOR','VALUE'):continue
                    if socket.is_linked and not socket.is_output:continue
                    fields.append((tree,socket.path_from_id('default_value'),False))
        return fields
    chans=channels()
    matrix=[np.empty((len(times),np.atleast_1d(item.path_resolve(field)).size),'f') for item,field,_ in chans]
    for k,timecode in enumerate(times):
        f=float(timecode)
        # Scripted motion is entirely driven by update(f). Avoid reevaluating
        # the depsgraph thousands of times during capture.
        rounded=round(f)
        # Clamp the outward endpoint if a shot script switches at an exact
        # integer. A single half-shutter of dwell is preferable to a flash.
        if f<first or f>last or (rounded in cuts and f<rounded) or (rounded+1 in cuts and f>rounded):
            update(rounded)
        else:
            update(int(f) if f.is_integer() else f)
        for j,o in enumerate(obs):
            q=o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler.to_quaternion()
            xyz[k,j]=(*o.location,*q,*o.scale,o.hide_render,o.hide_viewport)
        for a,(item,field,_) in zip(matrix,chans):a[k]=item.path_resolve(field)
        if k%48==0:print('Pose',k,'of',len(times),'in',round(time.perf_counter()-start_wall,2),flush=True)
    assert np.isfinite(xyz).all()
    used=0
    for j,o in enumerate(obs):
        a=xyz[:,j].copy()
        q=a[:,3:7]
        flips=np.sum(q[1:]*q[:-1],axis=1)<0
        q[1:]*=np.cumprod(np.where(flips,-1.,1.))[:,None]
        o.rotation_mode='QUATERNION'
        o.rotation_quaternion=q[0].tolist()
        # Matrix decomposition of rigid meshes often introduces tiny scale noise.
        if np.max(np.abs(a[:,7:10]-1))<2.e-6:
            a[:,7:10]=1
            o.scale=(1,1,1)
        for field,values,discrete in (('location',a[:,:3],False),('rotation_quaternion',q,False),('scale',a[:,7:10],False),('hide_render',a[:,10],True),('hide_viewport',a[:,11],True)):
            used+=store_action(o,field,values,times,discrete)
    for a,(item,field,discrete) in zip(matrix,chans):
        if np.max(np.abs(a-a[0]))>0:
            print('Parameter:',item.name,field,flush=True)
            used+=store_action(item,field,a,times,discrete)
    print('Animation keys',used,'seconds',round(time.perf_counter()-start_wall,3),flush=True)
    sc.render.use_motion_blur=flash>0
    sc.render.motion_blur_position='CENTER'
    sc.render.motion_blur_shutter=flash
    sc.frame_start=first
    sc.frame_end=last
    sc.name='Inertia • '+('Tangent' if base.name=='tangent' else 'The Braking Distance')
    for label,frame in markers.items():
        sc.timeline_markers.new(label,frame=frame)
    sc.frame_set(int(env.get('FAVORITE',first)))
    bpy.context.view_layer.update()
    if env.get('CHECK_BAKE','1')=='1':
        bad=[]
        for idx in np.linspace(0,len(times)-1,11,dtype=int):
            f=float(times[idx])
            whole=int(np.floor(f))
            sc.frame_set(whole,subframe=f-whole)
            for j,o in enumerate(obs):
                a=xyz[idx,j]
                err=max(np.max(abs(np.array(o.location)-a[:3])),
                        np.max(abs(np.array(o.scale)-a[7:10])),
                        abs(abs(np.dot(o.rotation_quaternion,a[3:7]))-1.))
                if err>.0001:bad.append((o.name,f,round(err,6)))
        print('Transform discrepancies',len(bad),bad[:4],flush=True)
        if bad:raise RuntimeError('Baked animation validation failed')
        sc.frame_set(int(env.get('FAVORITE',first)))
    sc.render.filepath='//frames/'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=8
                space.overlay.show_overlays=False
                space.shading.color_type='MATERIAL'
                space.shading.light='STUDIO'
                space.shading.use_scene_world_render=True
    if base.name in {'tangent','braking'} and env.get('FILM_SOUND','1')=='1':
        from soundstrip import attach
        attach(sc,base.name)
    pack_stills()
    sc.render.use_persistent_data=True
    bpy.context.preferences.filepaths.save_version=0
    name=env.get('NEGATIVE',base.name)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')),compress=True,relative_remap=True)
    print('Ready',name,'seconds',round(time.perf_counter()-start_wall,2),flush=True)
